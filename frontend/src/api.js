import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "",
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("edmo_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    const url = error.config?.url || "";
    if (error.response?.status === 401 && !url.includes("/api/auth/login")) {
      localStorage.removeItem("edmo_token");
      if (window.location.pathname !== "/login") {
        window.location.assign("/login");
      }
    }
    return Promise.reject(error);
  }
);

export function errorMessage(error) {
  const detail = error?.response?.data?.detail;
  if (!detail) {
    return "Something went wrong. Check that the API is running and try again.";
  }
  if (typeof detail === "string") {
    return detail;
  }
  if (Array.isArray(detail)) {
    return detail
      .map((item) => {
        if (typeof item === "string") return item;
        const loc = Array.isArray(item.loc) ? item.loc.filter((part) => part !== "body").join(" ") : "";
        return loc ? `${loc}: ${item.msg}` : item.msg;
      })
      .join(" ");
  }
  if (typeof detail === "object") {
    return [detail.message, ...(detail.errors || [])].filter(Boolean).join(" ");
  }
  return "Something went wrong. Try again.";
}

export function money(value) {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 2,
  }).format(Number(value) || 0);
}

export function estimateRegistrations(budget, costPerRegistration) {
  const amount = Number(budget);
  const cost = Number(costPerRegistration);
  if (!Number.isFinite(amount) || !Number.isFinite(cost) || cost <= 0 || amount <= 0) {
    return 0;
  }
  return Math.floor(amount / cost);
}

export const STATUS_LABELS = {
  draft: "Brief saved",
  recommended: "Recommendations ready",
  plan_approved: "Plan approved",
  drafts_ready: "Drafts ready",
  launched: "Launched",
};

export default api;
