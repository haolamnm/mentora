import { api } from "./api";
import type { MentorProfileInput } from "./session";

export type MyMentorProfile = Required<MentorProfileInput> & {
  user_id: string;
  credential_status: string;
};

export const getMyMentorProfile = () => api<MyMentorProfile>("/mentors/me/profile");

export const saveMyMentorProfile = (input: MentorProfileInput) =>
  api<MyMentorProfile>("/mentors/me/profile", "PUT", input);
