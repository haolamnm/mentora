import Link from "next/link";
import Image from "next/image";
import {
  Cards,
  Calendar,
  Verify,
  Like,
  Chat,
  Bookmark,
  Share,
  DocumentDownload,
  Document,
  Hashtag,
} from "reicon-react";

export default function Home() {
  const trendingTopics = [
    { tag: "#CS162-AVL-Trees", count: "142 learners active", uni: "HCMUS" },
    { tag: "#MTH251-DiscreteMath", count: "98 learners active", uni: "FTU / HCMUS" },
    { tag: "#C++-MemoryPointers", count: "87 learners active", uni: "HCMUT" },
    { tag: "#LeetCode-Blind75", count: "215 learners active", uni: "All Universities" },
  ];

  const suggestedMentors = [
    { name: "Hao Lam", role: "CS162 Mentor", uni: "HCMUS", gpa: "3.82 (A+)", match: "94%", route: "/profile" },
    { name: "Minh Anh", role: "Discrete Math", uni: "FTU", gpa: "3.89 (A+)", match: "88%", route: "/profile" },
    { name: "Duc Nguyen", role: "OOP & Systems", uni: "HCMUT", gpa: "3.75", match: "82%", route: "/profile" },
  ];

  const coreDeliverables = [
    { num: "1", title: "Discover & Match Cards", route: "/discover", desc: "Tinder-style mutual compatibility matching (94% fit)" },
    { num: "2", title: "Mentor Scope Portfolio", route: "/profile", desc: "LinkedIn-style showcase with explicit Can-Teach boundaries" },
    { num: "3", title: "Smart Booking Matrix", route: "/booking", desc: "10-minute conflict-free lock hold & Study Brief" },
    { num: "4", title: "Private Study Room", route: "/study-room", desc: "Split-pane video + Markdown & C++ with 0% recording" },
    { num: "5", title: "Post-Session Synthesis", route: "/post-session", desc: "Meowtor 3-day action plan & 3D active-recall flashcards" },
  ];

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 py-6 px-4 sm:px-6 lg:px-8">
      <div className="max-w-7xl mx-auto">
        
        {/* 3-Column Social Network Layout */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          
          {/* Left Column (3 Cols): User Card & Navigation */}
          <div className="lg:col-span-3 space-y-4">
            
            {/* User Mini Profile Card (Logged-in Learner: Anh Tri) */}
            <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-2xs">
              <div className="flex items-center gap-3 pb-3 border-b border-slate-100">
                <div className="w-12 h-12 rounded-xl bg-slate-900 text-white flex items-center justify-center font-black text-base border border-slate-300">
                  AT
                </div>
                <div>
                  <h3 className="font-extrabold text-sm text-slate-900">Anh Tri</h3>
                  <p className="text-xs text-slate-500">CS Year 2 • HCMUS</p>
                  <span className="inline-block mt-0.5 text-[10px] font-bold text-amber-800 bg-amber-50 px-1.5 py-0.2 rounded border border-amber-300">
                    Active Learner
                  </span>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-2 py-3 border-b border-slate-100 text-center">
                <div>
                  <div className="text-base font-black text-slate-900">12</div>
                  <div className="text-[10px] text-slate-500 font-medium">Sessions Taken</div>
                </div>
                <div>
                  <div className="text-base font-black text-amber-700">450 🪙</div>
                  <div className="text-[10px] text-slate-500 font-medium">Koban Tokens</div>
                </div>
              </div>

              <div className="pt-3">
                <Link
                  href="/profile"
                  className="block w-full py-2 text-center text-xs font-bold text-slate-700 hover:text-slate-950 bg-slate-50 hover:bg-slate-100 border border-slate-200 rounded-lg transition-colors"
                >
                  View My Learning Portfolio →
                </Link>
              </div>
            </div>

            {/* PA1 5 Core Screens Fast Jump */}
            <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-2xs">
              <div className="text-xs font-black uppercase tracking-wider text-slate-700 pb-2 mb-2 border-b border-slate-100 flex items-center justify-between">
                <span>PA1 Core Prototypes</span>
                <span className="text-[10px] bg-slate-100 px-1.5 py-0.5 rounded font-mono text-slate-600">5 Screens</span>
              </div>
              <div className="space-y-1.5">
                {coreDeliverables.map((s) => (
                  <Link
                    key={s.num}
                    href={s.route}
                    className="block p-2 rounded-lg hover:bg-slate-50 border border-transparent hover:border-slate-200 transition-colors"
                  >
                    <div className="text-xs font-bold text-slate-900 flex items-center gap-1.5">
                      <span className="w-4 h-4 rounded bg-slate-100 text-slate-700 flex items-center justify-center text-[10px] font-mono">
                        {s.num}
                      </span>
                      <span>{s.title}</span>
                    </div>
                    <p className="text-[11px] text-slate-500 ml-5.5 line-clamp-1">{s.desc}</p>
                  </Link>
                ))}
              </div>
            </div>

          </div>

          {/* Center Column (6 Cols): Main Academic Feed */}
          <div className="lg:col-span-6 space-y-4">
            
            {/* Create Study Post / Question Box */}
            <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-2xs">
              <div className="flex items-center gap-3">
                <div className="w-9 h-9 rounded-full bg-slate-900 text-white flex items-center justify-center text-xs font-bold flex-shrink-0">
                  AT
                </div>
                <input
                  type="text"
                  placeholder="Need help with CS162, Discrete Math, or C++? Ask the network..."
                  className="w-full text-xs px-3.5 py-2 bg-slate-50 hover:bg-slate-100 border border-slate-200 rounded-lg text-slate-900 placeholder:text-slate-500 focus:outline-none focus:bg-white focus:border-slate-400"
                />
              </div>
              <div className="mt-3 pt-3 border-t border-slate-100 flex items-center justify-between text-xs text-slate-600 font-medium">
                <div className="flex gap-4">
                  <button className="hover:text-slate-900 flex items-center gap-1.5 text-xs">
                    <Hashtag size={13} />
                    <span>Tag Course</span>
                  </button>
                  <button className="hover:text-slate-900 flex items-center gap-1.5 text-xs">
                    <Document size={13} />
                    <span>Attach Exercise</span>
                  </button>
                </div>
                <Link
                  href="/discover"
                  className="px-3.5 py-1.5 rounded-lg bg-amber-500 hover:bg-amber-400 text-slate-950 font-bold text-xs flex items-center gap-1.5"
                >
                  <Cards size={13} />
                  <span>Find Matching Mentors</span>
                </Link>
              </div>
            </div>

            {/* Feed Post 1: Mentor Availability Notification (Hao Lam) */}
            <article className="bg-white border border-slate-200 rounded-xl p-5 shadow-2xs">
              <div className="flex items-start justify-between">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-xl bg-amber-500 text-slate-950 flex items-center justify-center font-black text-sm border border-slate-900">
                    HL
                  </div>
                  <div>
                    <div className="flex items-center gap-1.5">
                      <Link href="/profile" className="font-extrabold text-sm text-slate-900 hover:underline">
                        Hao Lam
                      </Link>
                      <Verify size={14} className="text-emerald-700" weight="Filled" />
                      <span className="text-xs text-slate-400">• 2 hrs ago</span>
                    </div>
                    <p className="text-xs text-slate-500">Peer Mentor in Algorithms • HCMUS (Year 3)</p>
                  </div>
                </div>

                <div className="text-right">
                  <span className="inline-block px-2 py-0.5 rounded-md bg-amber-100 text-amber-900 border border-amber-300 text-xs font-bold">
                    Meowtor 94% Match
                  </span>
                </div>
              </div>

              <div className="mt-3 text-xs text-slate-800 leading-relaxed space-y-2">
                <p>
                  📢 <strong>Opening 2 study slots this Saturday (Oct 24)</strong> for <strong>CS162: Data Structures</strong>. We will focus on:
                </p>
                <ul className="list-disc pl-5 text-slate-700 space-y-1">
                  <li>Understanding AVL Tree Left-Right and Right-Left double rotations.</li>
                  <li>Coding <code>rotateRight</code> and <code>rotateLeft</code> with zero memory leaks.</li>
                  <li>Walkthrough of past midterm examination questions.</li>
                </ul>
              </div>

              {/* Embedded Session Box */}
              <div className="mt-3.5 p-3.5 rounded-lg bg-slate-50 border border-slate-200 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div>
                  <div className="text-xs font-bold text-slate-900">Saturday, Oct 24 • 14:00 - 15:00 (60 mins)</div>
                  <div className="text-[11px] text-slate-500 mt-0.5">Location: Mentora shared workspace (private, no audio/video) • 0 VND</div>
                </div>
                <Link
                  href="/booking"
                  className="px-4 py-2 rounded-lg bg-slate-900 hover:bg-slate-800 text-white text-xs font-bold whitespace-nowrap text-center flex items-center justify-center gap-1.5"
                >
                  <Calendar size={13} />
                  <span>Book Available Slot →</span>
                </Link>
              </div>

              {/* Social Interactions */}
              <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-xs text-slate-500 font-semibold">
                <button className="hover:text-slate-900 flex items-center gap-1.5">
                  <Like size={14} />
                  <span>Helpful (18)</span>
                </button>
                <button className="hover:text-slate-900 flex items-center gap-1.5">
                  <Chat size={14} />
                  <span>Questions (4)</span>
                </button>
                <button className="hover:text-slate-900 flex items-center gap-1.5">
                  <Bookmark size={14} />
                  <span>Bookmark</span>
                </button>
                <Link href="/profile" className="text-slate-900 hover:underline">
                  View Scope Details →
                </Link>
              </div>
            </article>

            {/* Feed Post 2: Learner Shared Resource (Minh Anh) */}
            <article className="bg-white border border-slate-200 rounded-xl p-5 shadow-2xs">
              <div className="flex items-start justify-between">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-xl bg-indigo-700 text-white flex items-center justify-center font-black text-sm">
                    MA
                  </div>
                  <div>
                    <div className="flex items-center gap-1.5">
                      <span className="font-extrabold text-sm text-slate-900">Minh Anh Le</span>
                      <Verify size={14} className="text-emerald-700" weight="Filled" />
                      <span className="text-xs text-slate-400">• 5 hrs ago</span>
                    </div>
                    <p className="text-xs text-slate-500">Year 4 Economics • FTU</p>
                  </div>
                </div>
                <span className="text-xs px-2 py-0.5 rounded bg-slate-100 text-slate-600 font-mono">
                  #MTH251
                </span>
              </div>

              <div className="mt-3 text-xs text-slate-800 leading-relaxed">
                Just shared my <strong>Discrete Mathematics: Logic &amp; Mathematical Induction Summary Sheet</strong> to the Mentora Resource Hub. Free to download with $0 egress fees via Cloudflare R2!
              </div>

              <div className="mt-3 p-3 rounded-lg bg-slate-50 border border-slate-200 flex items-center justify-between">
                <div className="flex items-center gap-2.5">
                  <Document size={22} className="text-slate-600" />
                  <div>
                    <div className="text-xs font-bold text-slate-900">MTH251_Induction_Cheatsheet.pdf</div>
                    <div className="text-[10px] text-slate-500">1.4 MB • 42 downloads today</div>
                  </div>
                </div>
                <button className="px-3 py-1.5 rounded bg-white hover:bg-slate-100 border border-slate-300 text-xs font-bold text-slate-800 flex items-center gap-1.5">
                  <DocumentDownload size={13} />
                  <span>Download</span>
                </button>
              </div>

              <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-xs text-slate-500 font-semibold">
                <button className="hover:text-slate-900 flex items-center gap-1.5">
                  <Like size={14} />
                  <span>Thanks (32)</span>
                </button>
                <button className="hover:text-slate-900 flex items-center gap-1.5">
                  <Chat size={14} />
                  <span>Comments (7)</span>
                </button>
                <button className="hover:text-slate-900 flex items-center gap-1.5">
                  <Share size={14} />
                  <span>Share</span>
                </button>
              </div>
            </article>

          </div>

          {/* Right Column (3 Cols): Meowtor Box & Trending Courses */}
          <div className="lg:col-span-3 space-y-4">
            
            {/* Meowtor Mascot Companion Box */}
            <div className="bg-[#FFFDF5] border border-amber-300 rounded-xl p-4 shadow-2xs">
              <div className="flex items-center gap-2.5 pb-2.5 border-b border-amber-200">
                <div className="w-8 h-8 rounded-lg overflow-hidden bg-white border border-amber-400 flex-shrink-0">
                  <Image
                    src="/meowtor-avatar.svg"
                    alt="Meowtor Mascot"
                    width={32}
                    height={32}
                    className="object-cover"
                  />
                </div>
                <div>
                  <h4 className="text-xs font-black text-slate-900">Meowtor Copilot</h4>
                  <p className="text-[10px] text-amber-900 font-semibold">Academic Cat Mascot</p>
                </div>
              </div>

              <p className="text-xs text-slate-700 mt-2.5 leading-relaxed font-medium">
                &ldquo;Nya~ Midterm season is here! I noticed you have CS162 exam in 5 days. Hao Lam has a 94% syllabus overlap.&rdquo;
              </p>

              <div className="mt-3 pt-2.5 border-t border-amber-200 flex items-center justify-between text-[11px] font-bold text-amber-900">
                <span>🪙 Koban: 450</span>
                <Link href="/discover" className="underline text-slate-900 flex items-center gap-1">
                  <span>Match Now</span>
                  <span>→</span>
                </Link>
              </div>
            </div>

            {/* Trending University Courses */}
            <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-2xs">
              <div className="text-xs font-black uppercase tracking-wider text-slate-700 pb-2 mb-2 border-b border-slate-100">
                Trending Courses
              </div>
              <div className="space-y-2.5">
                {trendingTopics.map((item, idx) => (
                  <div key={idx} className="flex items-start justify-between text-xs">
                    <div>
                      <div className="font-bold text-slate-900 hover:underline cursor-pointer">{item.tag}</div>
                      <div className="text-[10px] text-slate-500 font-medium">{item.count}</div>
                    </div>
                    <span className="text-[10px] font-semibold text-slate-600 bg-slate-100 px-1.5 py-0.5 rounded">
                      {item.uni}
                    </span>
                  </div>
                ))}
              </div>
            </div>

            {/* Suggested Peer Mentors */}
            <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-2xs">
              <div className="text-xs font-black uppercase tracking-wider text-slate-700 pb-2 mb-2 border-b border-slate-100">
                Suggested Mentors
              </div>
              <div className="space-y-3">
                {suggestedMentors.map((m, idx) => (
                  <div key={idx} className="flex items-center justify-between text-xs">
                    <div>
                      <div className="font-bold text-slate-900">{m.name}</div>
                      <div className="text-[10px] text-slate-500">{m.uni} • {m.role}</div>
                    </div>
                    <div className="text-right">
                      <span className="text-[10px] font-bold text-amber-800 bg-amber-100 px-1.5 py-0.5 rounded border border-amber-300">
                        {m.match}
                      </span>
                      <Link href={m.route} className="block text-[10px] text-slate-700 hover:underline mt-0.5">
                        View
                      </Link>
                    </div>
                  </div>
                ))}
              </div>
            </div>

          </div>

        </div>

      </div>
    </div>
  );
}
