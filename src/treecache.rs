//! A cache for what a page gets by walking the whole photo tree, such as
//! `/all`'s folder list.
//!
//! Walking the tree costs a read of every folder and a stat of every photo,
//! which is nearly all of `/all`'s time. The walk's result is cached, not the
//! rendered page: the header differs per visitor (an archive key holder gets
//! an extra tab, see `views::ARCHIVE_TAB`), and rendering is well under a
//! millisecond. A cached walk stays good for as long as two things hold:
//!
//! - **The tag index is the same one.** It is reloaded only when the database
//!   changes (see `tags::Cache`), so a different `Arc` means the withheld set
//!   may have moved.
//! - **No folder in the tree has a new mtime.** Adding, removing or renaming a
//!   photo or a folder changes the mtime of the folder it is in, so checking
//!   the ~100 folders catches every change to what is listed without touching
//!   the ~1,500 files. (A photo overwritten in place, keeping its name, is not
//!   caught. It changes nothing that is listed, only a roll's recency.)
//!
//! The folder mtimes are taken *before* the walk, so a change during the walk
//! leaves an older stamp and the next request rebuilds.

use std::path::{Path, PathBuf};
use std::sync::Arc;
use std::time::SystemTime;

use crate::paths::is_skipped_dir;
use crate::tags::TagIndex;

/// Every folder the walk would enter, with its mtime when the stamp was taken.
struct TreeStamp(Vec<(PathBuf, Option<SystemTime>)>);

fn mtime(path: &Path) -> Option<SystemTime> {
    std::fs::metadata(path).and_then(|m| m.modified()).ok()
}

impl TreeStamp {
    /// Same folders as `handlers::walk_groups`: no dot folders, no skipped
    /// ones, and not `work/` at the top. Blocking.
    fn take(root: &Path) -> Self {
        let mut dirs = Vec::new();
        let mut stack = vec![root.to_path_buf()];
        while let Some(dir) = stack.pop() {
            let stamp = mtime(&dir);
            if let Ok(read) = std::fs::read_dir(&dir) {
                for entry in read.flatten() {
                    let Ok(name) = entry.file_name().into_string() else {
                        continue;
                    };
                    if name.starts_with('.')
                        || is_skipped_dir(&name)
                        || (dir == root && name == "work")
                    {
                        continue;
                    }
                    if entry.file_type().is_ok_and(|t| t.is_dir()) {
                        stack.push(entry.path());
                    }
                }
            }
            dirs.push((dir, stamp));
        }
        TreeStamp(dirs)
    }

    /// True while no folder has changed since the stamp. Blocking.
    fn is_current(&self) -> bool {
        self.0.iter().all(|(dir, stamp)| mtime(dir) == *stamp)
    }
}

struct Entry<T> {
    index: Arc<TagIndex>,
    stamp: Arc<TreeStamp>,
    value: Arc<T>,
}

/// One cached walk. The lock is held while it is rebuilt, so a burst of
/// requests after a change waits for one walk instead of starting several.
pub struct TreeCache<T>(tokio::sync::Mutex<Option<Entry<T>>>);

impl<T> Default for TreeCache<T> {
    fn default() -> Self {
        Self(tokio::sync::Mutex::new(None))
    }
}

impl<T> TreeCache<T> {
    /// The cached value if it is still current, else `build`'s, cached.
    pub async fn get<E, F, Fut>(&self, root: &Path, index: Arc<TagIndex>, build: F) -> Result<Arc<T>, E>
    where
        F: FnOnce() -> Fut,
        Fut: std::future::Future<Output = Result<T, E>>,
    {
        let mut slot = self.0.lock().await;
        if let Some(entry) = slot.as_ref()
            && Arc::ptr_eq(&entry.index, &index)
        {
            let stamp = entry.stamp.clone();
            if tokio::task::spawn_blocking(move || stamp.is_current())
                .await
                .unwrap_or(false)
            {
                return Ok(entry.value.clone());
            }
        }
        let root = root.to_path_buf();
        let stamp = tokio::task::spawn_blocking(move || TreeStamp::take(&root))
            .await
            .map(Arc::new)
            .ok();
        let value = Arc::new(build().await?);
        // A failed stamp is not cached: the next request walks again.
        *slot = stamp.map(|stamp| Entry {
            index,
            stamp,
            value: value.clone(),
        });
        Ok(value)
    }
}
