import axios from "axios";
import { mockAdapter } from "./mockApi";

/**
 * The single HTTP client for the app. Only modules in src/shared/api may import it.
 * In development (VITE_USE_MOCK_API=true) requests are answered by the local mock API.
 */
export const http = axios.create({
  baseURL: "/api",
  timeout: 10_000,
  withCredentials: true,
  adapter: import.meta.env.VITE_USE_MOCK_API === "true" ? mockAdapter : undefined,
});
