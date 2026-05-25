const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api";

async function request<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const token =
    typeof window !== "undefined" ? localStorage.getItem("access_token") : null;

  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string>),
  };

  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (!res.ok) {
    const body = await res.json().catch(() => ({ detail: "Unknown error" }));
    throw new Error(body.detail || `HTTP ${res.status}`);
  }

  return res.json() as Promise<T>;
}

// Auth
export interface AuthResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  user: User;
}

export interface User {
  id: string;
  username: string;
  email: string;
  role: string;
  created_at: string;
}

export function login(username: string, password: string) {
  return request<AuthResponse>("/auth/login", {
    method: "POST",
    body: JSON.stringify({ username, password }),
  });
}

export function register(
  username: string,
  email: string,
  password: string,
  role: string = "employee"
) {
  return request<AuthResponse>("/auth/register", {
    method: "POST",
    body: JSON.stringify({ username, email, password, role }),
  });
}

// Requests
export interface SupplyRequest {
  id: string;
  employee_id: string;
  item_name: string;
  quantity: number;
  remarks: string | null;
  status: string;
  rejection_reason: string | null;
  reviewed_by: string | null;
  created_at: string;
  updated_at: string;
}

export function createRequest(data: {
  item_name: string;
  quantity: number;
  remarks?: string;
}) {
  return request<SupplyRequest>("/requests/", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export function getMyRequests() {
  return request<SupplyRequest[]>("/requests/my");
}

export function getAllRequests() {
  return request<SupplyRequest[]>("/requests/");
}

export function reviewRequest(
  requestId: string,
  action: "approve" | "reject",
  rejection_reason?: string
) {
  return request<SupplyRequest>(`/requests/${requestId}`, {
    method: "PATCH",
    body: JSON.stringify({ action, rejection_reason }),
  });
}

// Inventory
export interface InventoryItem {
  id: string;
  item_name: string;
  quantity: number;
  created_at: string;
  updated_at: string;
}

export function getInventory() {
  return request<InventoryItem[]>("/inventory/");
}

export function addInventoryItem(data: { item_name: string; quantity: number }) {
  return request<InventoryItem>("/inventory/", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export function updateInventoryItem(item_name: string, quantity: number) {
  return request<InventoryItem>(`/inventory/${encodeURIComponent(item_name)}`, {
    method: "PATCH",
    body: JSON.stringify({ quantity }),
  });
}

// History
export interface HistoryEntry {
  id: string;
  request_id: string;
  employee_id: string;
  item_name: string;
  quantity: number;
  remarks: string | null;
  status: string;
  event_type: string;
  rejection_reason: string | null;
  reviewed_by: string | null;
  event_timestamp: string;
}

export function getMyHistory() {
  return request<HistoryEntry[]>("/history/my");
}

export function getAllHistory() {
  return request<HistoryEntry[]>("/history/");
}
