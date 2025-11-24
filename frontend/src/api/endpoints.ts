import { api } from "./client";

export const AuthAPI = {
  login: (payload: { email: string; password: string }) => api.post("/auth/login", payload),
  registerOwner: (payload: {
    companyName: string;
    ownerName: string;
    email: string;
    password: string;
    serviceGroups: { name: string; description?: string }[];
  }) => api.post("/auth/register-owner", payload),
  registerEmployee: (payload: {
    companyCode: string;
    serviceGroupId: number;
    name: string;
    email: string;
    password: string;
  }) => api.post("/auth/register-employee", payload)
};

export const IssueAPI = {
  classify: (payload: {
    companyCode: string;
    customerName?: string;
    customerContact?: string;
    message: string;
    channel?: string;
  }) => api.post("/issues/classify", payload),
  list: () => api.get("/issues"),
  resolve: (issueId: number, payload: { resolutionNotes: string }) =>
    api.post(`/issues/${issueId}/resolve`, payload),
  samples: () => api.get("/issues/training-samples")
};

export const CompanyAPI = {
  serviceGroups: () => api.get("/company/service-groups"),
  publicServiceGroups: (companyCode: string) =>
    api.get(`/company/public/${companyCode}/service-groups`)
};

