
"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  BookOpen,
  CalendarDays,
  ClipboardCheck,
  ClipboardList,
  GraduationCap,
  LayoutDashboard,
  Settings,
  Users,
} from "lucide-react";

const navigation = [
  { label: "داشبورد", href: "/dashboard", icon: LayoutDashboard },
  { label: "دروس", href: "/dashboard/courses", icon: BookOpen },
  { label: "انتخاب واحد", href: "/dashboard/enrollments", icon: ClipboardList },
  { label: "برنامه هفتگی", href: "/dashboard/schedule", icon: CalendarDays },
  { label: "حضور و غیاب", href: "/dashboard/attendance", icon: ClipboardCheck },
    { label: "کلاس‌های من", href: "/dashboard/teaching", icon: BookOpen },
  { label: "دانشجویان", href: "/dashboard/students", icon: Users },
  { label: "اساتید", href: "/dashboard/instructors", icon: GraduationCap },
];

export default function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="hidden w-64 shrink-0 border-l border-[var(--border)] bg-white p-5 md:flex md:flex-col">
      <div className="mb-10 flex items-center gap-3 px-2">
        <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-[#3659d9] text-white">
          <GraduationCap size={25} />
        </div>
        <div>
          <h1 className="text-xl font-bold tracking-tight">UniCore</h1>
          <p className="text-xs text-gray-400">University Platform</p>
        </div>
      </div>

      <p className="mb-3 px-3 text-xs font-semibold text-gray-400">
        منوی اصلی
      </p>

      <nav className="flex flex-col gap-1">
        {navigation.map((item) => {
          const active = pathname === item.href;

          return (
            <Link
              key={item.href}
              href={item.href}
              className={`flex items-center gap-3 rounded-xl px-3 py-3 text-sm transition ${
                active
                  ? "bg-blue-50 font-semibold text-[#3659d9]"
                  : "text-gray-500 hover:bg-gray-50"
              }`}
            >
              <item.icon size={19} />
              {item.label}
            </Link>
          );
        })}
      </nav>

      <div className="mt-auto">
        <Link
          href="/dashboard/settings"
          className="flex items-center gap-3 rounded-xl px-3 py-3 text-sm text-gray-500 hover:bg-gray-50"
        >
          <Settings size={19} />
          تنظیمات
        </Link>
      </div>
    </aside>
  );
}
