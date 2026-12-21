
"use client";

import { useMemo, useState } from "react";
import Link from "next/link";
import { Bell, Search, LogOut, X } from "lucide-react";
import type { User } from "@/lib/api";

interface HeaderProps {
  user: User;
  onLogout: () => void;
}

export default function Header({ user, onLogout }: HeaderProps) {
  const [searchOpen, setSearchOpen] = useState(false);
  const [notificationOpen, setNotificationOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");

  const initial = user.full_name?.trim().charAt(0) || "U";
  const roles = user.roles || [];

  const navigation = [
    { label: "داشبورد", href: "/dashboard", keywords: "خانه آمار" },
    { label: "دروس", href: "/dashboard/courses", keywords: "کلاس درس" },
    { label: "انتخاب واحد", href: "/dashboard/enrollments", keywords: "ثبت نام واحد" },
    { label: "برنامه هفتگی", href: "/dashboard/schedule", keywords: "تقویم زمان بندی" },
    ...(roles.includes("student")
      ? [{ label: "حضور و غیاب", href: "/dashboard/attendance", keywords: "غیبت حضور" }]
      : []),
    ...(roles.includes("instructor")
      ? [{ label: "کلاس‌های من", href: "/dashboard/teaching", keywords: "تدریس استاد" }]
      : []),
    ...(roles.some((role) => ["admin", "department_manager"].includes(role))
      ? [
          { label: "دانشجویان", href: "/dashboard/students", keywords: "مدیریت دانشجو" },
          { label: "اساتید", href: "/dashboard/instructors", keywords: "مدیریت استاد" },
        ]
      : []),
  ];

  const searchResults = useMemo(() => {
    const query = searchQuery.trim().toLowerCase();

    if (!query) return navigation;

    return navigation.filter((item) =>
      `${item.label} ${item.keywords}`.toLowerCase().includes(query)
    );
  }, [searchQuery, roles.join(",")]);

  return (
    <header className="relative flex h-20 items-center justify-between border-b border-[var(--border)] bg-white px-5 md:px-9">
      <div>
        <h2 className="text-lg font-bold">داشبورد</h2>
        <p className="text-xs text-gray-400">
          به سامانه مدیریت دانشگاه خوش آمدید
        </p>
      </div>

      <div className="flex items-center gap-3">
        <div className="relative">
          <button
            type="button"
            aria-label="جستجو"
            aria-expanded={searchOpen}
            onClick={() => {
              setSearchOpen((open) => !open);
              setNotificationOpen(false);
              setSearchQuery("");
            }}
            className="rounded-xl border border-[var(--border)] p-2.5 text-gray-500 transition hover:bg-gray-50 hover:text-blue-600"
          >
            <Search size={19} />
          </button>

          {searchOpen && (
            <div className="absolute left-0 top-12 z-50 w-72 rounded-xl border border-gray-200 bg-white p-3 shadow-xl sm:w-80">
              <div className="mb-3 flex items-center justify-between">
                <p className="text-sm font-semibold text-gray-800">
                  جست‌وجوی صفحات
                </p>
                <button
                  type="button"
                  aria-label="بستن جستجو"
                  onClick={() => setSearchOpen(false)}
                  className="rounded-lg p-1 text-gray-400 hover:bg-gray-100"
                >
                  <X size={17} />
                </button>
              </div>

              <input
                autoFocus
                value={searchQuery}
                onChange={(event) => setSearchQuery(event.target.value)}
                placeholder="نام بخش موردنظر..."
                className="w-full rounded-lg border border-gray-200 px-3 py-2 text-sm outline-none focus:border-blue-500"
              />

              <div className="mt-2 max-h-64 overflow-y-auto">
                {searchResults.length > 0 ? (
                  searchResults.map((item) => (
                    <Link
                      key={item.href}
                      href={item.href}
                      onClick={() => setSearchOpen(false)}
                      className="block rounded-lg px-3 py-2.5 text-sm text-gray-600 transition hover:bg-blue-50 hover:text-blue-700"
                    >
                      {item.label}
                    </Link>
                  ))
                ) : (
                  <p className="py-5 text-center text-sm text-gray-400">
                    نتیجه‌ای پیدا نشد.
                  </p>
                )}
              </div>
            </div>
          )}
        </div>

        <div className="relative">
          <button
            type="button"
            aria-label="اعلان‌ها"
            aria-expanded={notificationOpen}
            onClick={() => {
              setNotificationOpen((open) => !open);
              setSearchOpen(false);
            }}
            className="rounded-xl border border-[var(--border)] p-2.5 text-gray-500 transition hover:bg-gray-50 hover:text-blue-600"
          >
            <Bell size={19} />
          </button>

          {notificationOpen && (
            <div className="absolute left-0 top-12 z-50 w-72 rounded-xl border border-gray-200 bg-white p-4 shadow-xl sm:w-80">
              <div className="mb-3 flex items-center justify-between">
                <p className="text-sm font-semibold text-gray-800">
                  اعلان‌ها
                </p>
                <button
                  type="button"
                  aria-label="بستن اعلان‌ها"
                  onClick={() => setNotificationOpen(false)}
                  className="rounded-lg p-1 text-gray-400 hover:bg-gray-100"
                >
                  <X size={17} />
                </button>
              </div>

              <div className="py-6 text-center">
                <Bell className="mx-auto mb-2 text-gray-300" size={28} />
                <p className="text-sm text-gray-500">
                  در حال حاضر اعلان جدیدی وجود ندارد.
                </p>
              </div>
            </div>
          )}
        </div>

        <div className="flex h-10 w-10 items-center justify-center rounded-full bg-blue-100 font-bold text-blue-700">
          {initial}
        </div>

        <div className="hidden sm:block">
          <p className="text-sm font-semibold text-gray-800">
            {user.full_name}
          </p>
          <p className="text-xs text-gray-400">{user.roles.join("، ")}</p>
        </div>

        <button
          type="button"
          onClick={onLogout}
          aria-label="خروج از حساب"
          title="خروج از حساب"
          className="rounded-xl border border-[var(--border)] p-2.5 text-gray-500 transition hover:bg-red-50 hover:text-red-600"
        >
          <LogOut size={19} />
        </button>
      </div>
    </header>
  );
}
