/**
 * One header and section switcher for every administrator screen (S4-34, SCRUM-86).
 * Credentials live on /admin; reports, resources and the catalogue on /admin/resources.
 * Before this, both pages had their own header and /admin/resources kept a second,
 * pending-only credential queue next to the full one on /admin.
 */
import Link from "next/link";

export type AdminSection = "credentials" | "reports" | "catalogue";

const SECTIONS: { key: AdminSection; label: string; href: string }[] = [
  { key: "credentials", label: "Credentials", href: "/admin" },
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
      <h1 className="text-2xl sm:text-3xl font-extrabold tracking-[-0.02em] text-[#18223B]">Administration</h1>
      <p className="text-sm text-[#5B6680] mt-1">
        {userName ? <>Signed in as <strong>{userName}</strong>. </> : null}
        Every decision is recorded with your account and a written reason.
      </p>
      <nav aria-label="Administration sections" className="mt-5">
        <ul className="flex flex-wrap gap-2">
          {SECTIONS.map(section => {
            const active = section.key === current;
            const count = counts[section.key];
            return (
              <li key={section.key}>
                <Link
                  href={section.href}
                  aria-current={active ? "page" : undefined}
                  className={`inline-block px-4 py-2 text-sm font-semibold rounded-[5px] border-[1.5px] no-underline ${
                    active ? "bg-[#18223B] text-white border-[#18223B]" : "bg-white text-[#18223B] border-[#D7DCE7] hover:bg-[#EEF1F7]"
                  } ${focus}`}
                >
                  {section.label}{count !== undefined ? ` (${count})` : ""}
                </Link>
              </li>
            );
          })}
        </ul>
      </nav>
    </header>
  );
}
