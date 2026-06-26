import { apiRequest } from "./axios";

export const dashboardApi = {
  getReportsSummary: () => apiRequest("/reports/summary"),
};
