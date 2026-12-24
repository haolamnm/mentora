"use client";

/**
 * Administrator account review (UC-16, specs/015-account-suspension).
 * Suspending signs a person out everywhere and cancels their future sessions, so
 * the consequences are shown and a written reason is required before the action.
 * The server refuses every request from a non-administrator.
 */
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState, type FormEvent } from "react";
import AdminNav from "@/components/admin/AdminNav";
import StudySkeleton from "@/components/StudySkeleton";
import { listAccounts, setAccountStatus, type Account, type AccountStatus } from "@/lib/account-api";
import { grotesk } from "@/lib/fonts";
import { homeFor, loadSession, loginHref, type SessionUser } from "@/lib/session";

const FILTERS: { value: AccountStatus | ""; label: string }[] = [
  { value: "", label: "All" },
  { value: "active", label: "Active" },
  { value: "suspended", label: "Suspended" },
];

const focus =
  "focus-visible:outline focus-visible:outline-[3px] focus-visible:outline-offset-2 focus-visible:outline-[#2346D5]";

const stamp = (iso: string) =>
  new Intl.DateTimeFormat("en-GB", { dateStyle: "medium", timeStyle: "short", timeZone: "Asia/Ho_Chi_Minh" }).format(new Date(iso));

function AccountRow({ account, onChanged }: { account: Account; onChanged: (message: string) => Promise<void> }) {
  const [open, setOpen] = useState(false);
  const [reason, setReason] = useState("");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const suspended = account.status === "suspended";

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (reason.trim().length < 3) { setError("Write a reason of at least 3 characters."); return; }
    setSaving(true); setError("");
    try {
      const result = await setAccountStatus(account.id, suspended ? "restore" : "suspend", reason.trim());
      const n = result.cancelled_bookings;
      await onChanged(suspended
        ? `${account.name} can sign in again. Cancelled sessions were not restored.`
        : `${account.name} is suspended. ${n} future session${n === 1 ? " was" : "s were"} cancelled.`);
    } catch (problem) {
      setError((problem as Error).message); setSaving(false);
    }
  }

  return (
    <li data-testid="account" className="rounded-[4px] border-[1.5px] border-[#DCE2EE] bg-white p-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="min-w-0">
          <h2 className="text-base font-extrabold tracking-[-0.01em]">{account.name}</h2>
          <p className="mt-0.5 break-words text-sm text-[#5B6680]">
            {account.role[0].toUpperCase() + account.role.slice(1)} · {account.email ?? "no email on file"} ·{" "}
            <strong data-testid="account-status" className={suspended ? "text-[#B8322A]" : "text-[#1E6B45]"}>{suspended ? "Suspended" : "Active"}</strong>
          </p>
        </div>
        {account.role === "admin" ? (
          <p className="text-sm text-[#5B6680]">Administrator accounts are managed by the team.</p>
        ) : !open && (
          <button type="button" onClick={() => setOpen(true)}
            className={`rounded-[5px] border-[1.5px] bg-white px-4 py-1.5 text-sm font-bold ${suspended ? "border-[#1E6B45] text-[#1E6B45] hover:bg-[#E8F4EC]" : "border-[#B8322A] text-[#B8322A] hover:bg-[#FDECEA]"} ${focus}`}>
            {suspended ? "Restore" : "Suspend"}
          </button>
        )}
      </div>
      {account.last_reason && account.last_decided_at && (
        <p className="mt-3 text-sm text-[#5B6680]">
          {account.last_action === "suspend" ? "Suspended" : "Restored"} {stamp(account.last_decided_at)}: {account.last_reason}
        </p>
      )}
      {open && (
        <form onSubmit={event => void submit(event)} className="mt-4 space-y-3 border-t border-[#DCE2EE] pt-4">
          <p className="max-w-[65ch] text-sm">
            {suspended
              ? "They can sign in again and appear in search. Sessions cancelled by the suspension stay cancelled."
              : "They are signed out everywhere and hidden from search and the feed. Their future sessions are cancelled. Completed sessions and reviews are kept."}
          </p>
          <label className="block text-sm font-bold">Reason
            <textarea rows={2} maxLength={1000} value={reason} onChange={event => setReason(event.target.value)}
              className={`mt-1 block w-full rounded-[5px] border-[1.5px] border-[#C5CEDF] bg-[#FCFDFF] px-3 py-2 text-sm font-normal focus:border-[#2346D5] ${focus}`} />
          </label>
          {error && <p role="alert" className="text-sm font-semibold text-[#B8322A]">{error}</p>}
          <div className="flex flex-wrap gap-2.5">
            <button type="submit" disabled={saving}
              className={`rounded-[5px] border-[1.5px] px-4 py-1.5 text-sm font-bold text-white disabled:opacity-50 ${suspended ? "border-[#1E6B45] bg-[#1E6B45] hover:bg-[#175536]" : "border-[#B8322A] bg-[#B8322A] hover:bg-[#96271F]"} ${focus}`}>
              {saving ? "Saving…" : suspended ? "Restore account" : "Suspend account"}
            </button>
            <button type="button" disabled={saving} onClick={() => { setOpen(false); setError(""); }}
              className={`rounded-[5px] border-[1.5px] border-[#C5CEDF] bg-white px-4 py-1.5 text-sm font-bold hover:border-[#18223B] ${focus}`}>
              Keep as is
            </button>
          </div>
        </form>
      )}
    </li>
  );
}

export default function AdminAccountsPage() {
  const router = useRouter();
  const [user, setUser] = useState<SessionUser | null>(null);
  const [search, setSearch] = useState("");
  const [query, setQuery] = useState("");
  const [filter, setFilter] = useState<AccountStatus | "">("");
  const [accounts, setAccounts] = useState<Account[] | null>(null);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const load = useCallback(async () => {
    try {
      const session = await loadSession();
      if (!session.user) { router.replace(loginHref("/admin/accounts", session.expired ? "expired" : "signin")); return; }
      if (session.user.role !== "admin") { router.replace(homeFor(session.user)); return; }
      setUser(session.user);
      setAccounts((await listAccounts(query, filter)).items);
      setError("");
    } catch (problem) {
      setError((problem as Error).message);
    }
  }, [filter, query, router]);

  useEffect(() => { void Promise.resolve().then(load); }, [load]);

  return (
    <div className={`${grotesk.className} min-h-[calc(100dvh-64px)] study-canvas overflow-x-clip px-4 py-9 text-[#18223B] sm:px-8`}>
      <div className="mx-auto max-w-[1060px]">
        <AdminNav current="accounts" userName={user?.name} />
        <form role="search" className="mb-5 flex flex-wrap items-end gap-3" onSubmit={event => { event.preventDefault(); setNotice(""); setQuery(search.trim()); }}>
          <label className="min-w-0 flex-1 basis-60 text-sm font-bold">Find by name or email
            <input type="search" value={search} maxLength={100} onChange={event => setSearch(event.target.value)}
              className={`mt-1 block w-full rounded-[5px] border-[1.5px] border-[#C5CEDF] bg-white px-3 py-2 text-sm font-normal ${focus}`} />
          </label>
          <button type="submit" className={`rounded-[5px] border-[1.5px] border-[#2346D5] bg-[#2346D5] px-4 py-2 text-sm font-bold text-white hover:bg-[#1A35A6] ${focus}`}>Search</button>
          <div className="flex flex-wrap gap-1.5" role="group" aria-label="Filter by status">
            {FILTERS.map(option => (
              <button key={option.label} type="button" aria-pressed={filter === option.value} onClick={() => { setNotice(""); setFilter(option.value); }}
                className={`rounded-[5px] border-[1.5px] px-3.5 py-2 text-sm font-bold ${filter === option.value ? "border-[#18223B] bg-[#18223B] text-white" : "border-[#C5CEDF] bg-white hover:border-[#18223B]"} ${focus}`}>
                {option.label}
              </button>
            ))}
          </div>
        </form>

        {error && (
          <div role="alert" className="mb-4 rounded-[4px] border-[1.5px] border-[#B8322A] bg-[#FFF5F4] px-4 py-3 text-sm font-semibold text-[#7D1F19]">
            {error} <button type="button" className="underline" onClick={() => void load()}>Try again</button>
          </div>
        )}
        {notice && <p role="status" className="mb-4 rounded-[4px] border-[1.5px] border-[#1E6B45] bg-[#E8F4EC] px-4 py-3 text-sm font-semibold text-[#174F34]">{notice}</p>}

        {!accounts ? (!error && <StudySkeleton rows={3} label="Loading accounts…" />)
          : accounts.length === 0 ? <p className="rounded-[4px] border-[1.5px] border-dashed border-[#C5CEDF] bg-white p-6 text-sm text-[#5B6680]">No account matches.</p>
          : (
            <>
              {accounts.length === 100 && <p className="mb-3 text-sm text-[#5B6680]">Showing the first 100 accounts. Search to narrow the list.</p>}
              <ul className="space-y-3">
                {accounts.map(account => (
                  <AccountRow key={`${account.id}-${account.status}`} account={account}
                    onChanged={async message => { setNotice(message); await load(); }} />
                ))}
              </ul>
            </>
          )}
      </div>
    </div>
  );
}
