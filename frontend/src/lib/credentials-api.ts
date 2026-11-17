import { api } from "./api";

/** Typed client for mentor credential claims and administrator review (SCRUM-111). */
export type CredentialKind = "degree" | "certificate" | "license" | "experience";
export type CredentialStatus = "pending" | "approved" | "rejected";
export type CredentialOutcome = "approved" | "rejected";

export type CredentialRecord = {
  id: string;
  mentor_id: string;
  kind: CredentialKind;
  evidence: string;
  status: CredentialStatus;
  submitted_at: string;
  decision_reason: string | null;
};

export type CredentialList = {
  items: CredentialRecord[];
  credential_status: string;
};

export type QueueItem = CredentialRecord & {
  mentor_name: string;
  mentor_email: string | null;
  credential_status: string;
};

export type CredentialQueue = {
  items: QueueItem[];
  total: number;
};

export type CredentialDecision = {
  credential_id: string;
  mentor_id: string;
  outcome: CredentialOutcome;
  reason: string;
  decided_by: string;
  decided_at: string;
  credential_status: string;
};

export const CREDENTIAL_KINDS: { value: CredentialKind; label: string }[] = [
  { value: "degree", label: "Degree" },
  { value: "certificate", label: "Certificate" },
  { value: "license", label: "License" },
  { value: "experience", label: "Work experience" },
];

export function kindLabel(kind: string): string {
  return CREDENTIAL_KINDS.find(item => item.value === kind)?.label ?? kind;
}

/** Mentors see only their own claims; the server decides that, not this client. */
export const listMyCredentials = () => api<CredentialList>("/mentors/me/credentials");

export const submitCredential = (kind: CredentialKind, evidence: string) =>
  api<CredentialRecord>("/mentors/me/credentials", "POST", { kind, evidence });

export const listCredentialQueue = (status: CredentialStatus | "") =>
  api<CredentialQueue>(`/admin/credentials${status ? `?status=${status}` : ""}`);

export const decideCredential = (
  credentialId: string,
  outcome: CredentialOutcome,
  reason: string,
) =>
  api<CredentialDecision>(`/admin/credentials/${credentialId}/decision`, "POST", {
    outcome,
    reason,
  });
