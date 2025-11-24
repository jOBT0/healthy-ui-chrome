export async function isLoggedIn(): Promise<boolean> {
  return new Promise((resolve) => {
    chrome.storage.local.get(["logged_in"], (res) => {
      resolve(Boolean(res.logged_in));
    });
  });
}
