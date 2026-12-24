import { api } from "./api";
import type { Role } from "./session";

/** Typed client for administrator account review (UC-16, specs/015-account-suspension). */
export type AccountStatus = "active" | "suspended";
export type Account = {
  id: string;
  name: string;
  email: string | null;
  role: Role;
  status: AccountStatus;
  last_action: "suspend" | "restore" | null;
  last_reason: string | null;
  last_decided_at: string | null;
};

export const listAccounts = (query: string, status: AccountStatus | "") =>
  api<{ items: Account[]; total: number }>(`/admin/accounts?${new URLSearchParams({ q: query, status })}`);

export const setAccountStatus = (id: string, action: "suspend" | "restore", reason: string) =>
  api<{ id: string; status: AccountStatus; cancelled_bookings: number }>(
    `/admin/accounts/${encodeURIComponent(id)}/status`, "POST", { action, reason });
