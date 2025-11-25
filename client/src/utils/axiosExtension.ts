import axios from "axios";

const api = axios.create({
  baseURL: "http://127.0.0.1:5000/api"
});

// Load token from Chrome extension storage
async function getAccessToken(): Promise<string | null> {
  return new Promise((resolve) => {
    chrome.storage.local.get(
      ["access_token"],
      (res: { access_token?: string }) => {
        resolve(res.access_token ?? null);
      }
    );
  });
}

// Attach Authorization header before every request
api.interceptors.request.use(async (config) => {
  const token = await getAccessToken();

  if (token) {
    (config.headers as any) = (config.headers || {});
    (config.headers as any)["Authorization"] = `Bearer ${token}`;
  }

  return config;
});

export default api;
