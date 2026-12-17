//! A value read out of the digiKam database, kept until the database changes.
//!
//! The site reads the database per request, and some of those reads are slow:
//! the people count and the portfolio sections both carry the withheld filter's
//! correlated subquery for every tagged photo. Neither answer can change unless
//! the database file does, so each is computed once and reused until the file's
//! mtime moves. digiKam writes the file in place and `build.sh --db-only` replaces it,
//! and both move the mtime, so a re-tag still shows up on the next request
//! without a restart.
//!
//! Same freshness rule as [`crate::tags::Cache`], which predates this and keeps
//! its own copy because it has a different failure policy (it serves the last
//! good index rather than an error).

use std::future::Future;
use std::path::{Path, PathBuf};
use std::sync::Arc;
use std::time::SystemTime;

use anyhow::Result;

pub struct DbCache<T> {
    /// An async lock, held across the load on purpose: requests that arrive
    /// together against a cold or stale cache (every face tile on /people, say)
    /// wait for one query rather than each running their own.
    slot: tokio::sync::Mutex<Option<(SystemTime, Arc<T>)>>,
}

impl<T> Default for DbCache<T> {
    fn default() -> Self {
        Self {
            slot: tokio::sync::Mutex::new(None),
        }
    }
}

impl<T> DbCache<T> {
    /// The cached value, or a fresh one from `load` if the database has changed
    /// since it was read.
    ///
    /// A failed load is returned as the error and not cached, so the next
    /// request tries again. An unreadable mtime is never a cache hit: nothing is
    /// stored against it, so every request reloads rather than one stale answer
    /// being served forever.
    pub async fn get<F, Fut>(&self, db_path: &Path, load: F) -> Result<Arc<T>>
    where
        F: FnOnce(PathBuf) -> Fut,
        Fut: Future<Output = Result<T>>,
    {
        let mut slot = self.slot.lock().await;
        let mtime = tokio::fs::metadata(db_path).await.and_then(|m| m.modified()).ok();
        if let (Some(mtime), Some((seen, value))) = (mtime, slot.as_ref())
            && *seen == mtime
        {
            return Ok(value.clone());
        }
        let value = Arc::new(load(db_path.to_path_buf()).await?);
        *slot = mtime.map(|m| (m, value.clone()));
        Ok(value)
    }
}
