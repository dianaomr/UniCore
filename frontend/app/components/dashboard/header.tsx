
"use client";

import { Bell, Search, LogOut } from "lucide-react";
import { User } from "@/lib/api";

interface HeaderProps {
  user: User;
  onLogout: () => void;
}

export default function Header({ user, onLogout }: HeaderProps) {
  const initial = user.full_name?.trim().charAt(0) || "U";

  return (
    <header className="flex h-20 items-center justify-between border-b border-[var(--border)] bg-white px-5 md:px-9">
      <div>
        <h2 className="text-lg font-bold">داشبورد</h2>
        <p className="text-xs text-gray-400">
          به سامانه مدیریت دانشگاه خوش آمدید
        </p>
      </div>

      <div className="flex items-center gap-3">
        <button
          type="button"
          aria-label="جستجو"
          className="hidden rounded-xl border border-[var(--border)] p-2.5 text-gray-500 sm:block"
        >
          <Search size={19} />
        </button>

        <button
          type="button"
          aria-label="اعلان‌ها"
          className="rounded-xl border border-[var(--border)] p-2.5 text-gray-500"
        >
          <Bell size={19} />
        </button>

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
