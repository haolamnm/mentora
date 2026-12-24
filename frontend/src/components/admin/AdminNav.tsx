/**
 * One header and section switcher for every administrator screen (S4-34, SCRUM-86).
 * Credentials live on /admin; reports, resources and the catalogue on /admin/resources.
 * Before this, both pages had their own header and /admin/resources kept a second,
 * pending-only credential queue next to the full one on /admin.
 */
import Link from "next/link";

export type AdminSection = "credentials" | "accounts" | "reports" | "catalogue";

const SECTIONS: { key: AdminSection; label: string; href: string }[] = [
  { key: "credentials", label: "Credentials", href: "/admin" },
  { key: "accounts", label: "Accounts", href: "/admin/accounts" },
  { key: "reports", label: "Reports & resources", href: "/admin/resources?tab=reports" },
  { key: "catalogue", label: "Catalogue", href: "/admin/resources?tab=catalogue" },
];

const focus =
  "focus-visible:outline focus-visible:outline-[3px] focus-visible:outline-offset-2 focus-visible:outline-[#2346D5]";

export default function AdminNav({ current, userName, counts = {} }: {
  current: AdminSection;
  userName?: string;
  counts?: Partial<Record<AdminSection, number>>;
}) {
  return (
    <header className="mb-6">
      <h1 className="text-3xl sm:text-4xl font-extrabold tracking-[-0.03em] text-[#18223B] leading-tight">
        Administration
      </h1>
      <p className="text-sm text-[#5B6680] mt-1.5 max-w-[65ch]">
        {userName ? <>Signed in as <strong className="text-[#18223B]">{userName}</strong>. </> : null}
        Every decision is recorded with your account and a written reason.
      </p>
      <nav aria-label="Administration sections" className="mt-5">
        <ul className="flex flex-wrap gap-2.5">
          {SECTIONS.map(section => {
            const active = section.key === current;
            const count = counts[section.key];
            return (
              <li key={section.key}>
                <Link
                  href={section.href}
                  aria-current={active ? "page" : undefined}
                  className={`inline-flex items-center gap-1.5 px-4 py-2 text-sm font-bold rounded-[5px] border-[1.5px] no-underline transition-all duration-150 active:translate-y-px ${
                    active
                      ? "bg-[#FFE45C] text-[#18223B] border-[#18223B] shadow-[3px_3px_0_#2346D5]"
                      : "bg-white text-[#18223B] border-[#C5CEDF] hover:border-[#18223B] hover:bg-[#EEF1F7]"
                  } ${focus}`}
                >
                  <span>{section.label}</span>
                  {count !== undefined && (
                    <>
                      {" "}
                      <span className="tabular-nums rounded-[3px] border border-[#18223B]/20 bg-white/75 px-1.5 py-0 text-xs">
                        ({count})
                      </span>
                    </>
                  )}
                </Link>
              </li>
            );
          })}
        </ul>
      </nav>
    </header>
  );
}
