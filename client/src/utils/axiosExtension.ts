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

// Get refresh token from Chrome extension storage
async function getRefreshToken(): Promise<string | null> {
  return new Promise((resolve) => {
    chrome.storage.local.get(
      ["refresh_token"],
      (res: { refresh_token?: string }) => {
        resolve(res.refresh_token ?? null);
      }
    );
  });
}

// Save new access token to Chrome extension storage
async function setAccessToken(token: string): Promise<void> {
  return new Promise((resolve) => {
    chrome.storage.local.set({ access_token: token }, resolve);
  });
}

// Refresh the access token using the refresh token
async function refreshAccessToken(): Promise<string | null> {
  const refreshToken = await getRefreshToken();
  if (!refreshToken) {
    return null;
  }

  try {
    const response = await axios.post("http://127.0.0.1:5000/api/auth/refresh", {
      refresh_token: refreshToken
    });

    const newAccessToken = response.data.access_token;
    await setAccessToken(newAccessToken);
    return newAccessToken;
  } catch (error) {
    // Refresh failed - user needs to log in again
    console.error("Token refresh failed:", error);
    return null;
  }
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

// Handle 401 responses by refreshing the token and retrying
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    // If we get a 401 and haven't already tried to refresh
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      const newToken = await refreshAccessToken();
      if (newToken) {
        // Retry the original request with the new token
        originalRequest.headers["Authorization"] = `Bearer ${newToken}`;
        return api(originalRequest);
      }
    }

    return Promise.reject(error);
  }
);

export default api;
