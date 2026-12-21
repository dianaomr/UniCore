
"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Sidebar from "../components/dashboard/sidebar";
import Header from "../components/dashboard/header";
import { getCurrentUser, getToken, removeToken, User } from "@/lib/api";

export default function DashboardLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);
  const [checking, setChecking] = useState(true);

  useEffect(() => {
    let active = true;

    async function checkAuthentication() {
      if (!getToken()) {
        router.replace("/login");
        return;
      }

      try {
        const currentUser = await getCurrentUser();

        if (active) {
          setUser(currentUser);
          setChecking(false);
        }
      } catch {
        removeToken();
        router.replace("/login");
      }
    }

    checkAuthentication();

    return () => {
      active = false;
    };
  }, [router]);

  function handleLogout() {
    removeToken();
    router.replace("/login");
  }

  if (checking || !user) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[var(--background)]">
        <p className="text-sm text-gray-500">در حال بررسی حساب کاربری...</p>
      </div>
    );
  }

  return (
    <main className="min-h-screen md:flex">
      <Sidebar user={user} />
      <section className="min-w-0 flex-1">
        <Header user={user} onLogout={handleLogout} />
        {children}
      </section>
    </main>
  );
}
