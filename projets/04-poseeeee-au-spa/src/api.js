import axios from "axios";
import { API_URL, ADMIN_TOKEN } from "./config";

const api = axios.create({ baseURL: API_URL });

api.interceptors.request.use((config) => {
  const jeton = localStorage.getItem("jeton");
  if (jeton) config.headers.Authorization = "Bearer " + jeton;
  return config;
});

api.interceptors.response.use((reponse) => {
  console.log("API", reponse.config.url, reponse.data);
  return reponse;
});

export const adminApi = axios.create({
  baseURL: API_URL + "/admin",
  headers: { Authorization: "Bearer " + ADMIN_TOKEN },
});

export default api;
