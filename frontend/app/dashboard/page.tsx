
"use client";

import Link from "next/link";
import {
  BookOpen,
  Users,
  GraduationCap,
  ClipboardList,
  CalendarDays,
  ArrowLeft,
  Clock,
  CheckCircle2,
  Bell,
} from "lucide-react";

const stats = [
  {
    title: "دروس ارائه‌شده",
    value: "۲۱",
    description: "دروس ثبت‌شده در سامانه",
    icon: BookOpen,
    color: "bg-blue-50 text-blue-600",
  },
  {
    title: "دانشجویان",
    value: "۱۵۰",
    description: "دانشجویان ثبت‌شده",
    icon: Users,
    color: "bg-purple-50 text-purple-600",
  },
  {
    title: "استادان",
    value: "۱۲",
    description: "اعضای هیئت علمی",
    icon: GraduationCap,
    color: "bg-green-50 text-green-600",
  },
  {
    title: "انتخاب واحدها",
    value: "۸۶",
    description: "ثبت‌نام‌های انجام‌شده",
    icon: ClipboardList,
    color: "bg-orange-50 text-orange-600",
  },
];

const quickLinks = [
  {
    title: "مدیریت دروس",
    description: "مشاهده فهرست دروس دانشگاه",
    href: "/dashboard/courses",
    icon: BookOpen,
  },
  {
    title: "مدیریت دانشجویان",
    description: "مشاهده اطلاعات دانشجویان",
    href: "/dashboard/students",
    icon: Users,
  },
  {
    title: "مدیریت استادان",
    description: "مشاهده اطلاعات استادان",
    href: "/dashboard/instructors",
    icon: GraduationCap,
  },
  {
    title: "انتخاب واحد",
    description: "مدیریت ثبت‌نام دروس",
    href: "/dashboard/enrollments",
    icon: ClipboardList,
  },
  {
    title: "برنامه هفتگی",
    description: "مشاهده برنامه کلاس‌ها",
    href: "/dashboard/schedule",
    icon: CalendarDays,
  },
  {
    title: "تنظیمات",
    description: "مدیریت تنظیمات سامانه",
    href: "/dashboard/settings",
    icon: Bell,
  },
];

export default function DashboardPage() {
  return (
    <div className="p-5 md:p-9">
      <div className="mb-8 flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold text-[#172033]">
            داشبورد
          </h1>
          <p className="mt-2 text-sm text-gray-400">
            به سامانه مدیریت آموزشی UniCore خوش آمدید.
          </p>
        </div>

        <div className="flex items-center gap-2 rounded-xl border border-[var(--border)] bg-white px-4 py-3 text-sm text-gray-500">
          <CalendarDays size={17} />
          <span>پنل مدیریت آموزشی</span>
        </div>
      </div>

      <section className="mb-8 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {stats.map((stat) => {
          const Icon = stat.icon;

          return (
            <div
              key={stat.title}
              className="rounded-2xl border border-[var(--border)] bg-white p-5"
            >
              <div className="flex items-center justify-between">
                <div className={`rounded-xl p-3 ${stat.color}`}>
                  <Icon size={22} />
                </div>
                <span className="text-xs text-gray-400">
                  آمار سامانه
                </span>
              </div>

              <p className="mt-5 text-3xl font-bold text-[#172033]">
                {stat.value}
              </p>

              <h2 className="mt-2 text-sm font-medium text-gray-600">
                {stat.title}
              </h2>

              <p className="mt-1 text-xs text-gray-400">
                {stat.description}
              </p>
            </div>
          );
        })}
      </section>

      <section className="mb-8 rounded-2xl border border-[var(--border)] bg-white p-5 md:p-6">
        <div className="mb-5 flex items-center justify-between">
          <div>
            <h2 className="font-bold text-[#172033]">
              دسترسی سریع
            </h2>
            <p className="mt-1 text-xs text-gray-400">
              دسترسی به بخش‌های مختلف سامانه
            </p>
          </div>

          <ArrowLeft size={19} className="text-gray-400" />
        </div>

        <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
          {quickLinks.map((item) => {
            const Icon = item.icon;

            return (
              <Link
                key={item.href}
                href={item.href}
                className="group flex items-center gap-4 rounded-xl border border-[var(--border)] p-4 transition hover:border-blue-200 hover:bg-blue-50/40"
              >
                <div className="rounded-xl bg-blue-50 p-3 text-blue-600 transition group-hover:bg-blue-100">
                  <Icon size={21} />
                </div>

                <div className="min-w-0 flex-1">
                  <h3 className="text-sm font-semibold text-[#172033]">
                    {item.title}
                  </h3>
                  <p className="mt-1 text-xs text-gray-400">
                    {item.description}
                  </p>
                </div>

                <ArrowLeft
                  size={16}
                  className="text-gray-300 transition group-hover:text-blue-600"
                />
              </Link>
            );
          })}
        </div>
      </section>

      <section className="rounded-2xl border border-[var(--border)] bg-white p-5 md:p-6">
        <div className="mb-5 flex items-center gap-3">
          <div className="rounded-xl bg-green-50 p-3 text-green-600">
            <Clock size={21} />
          </div>

          <div>
            <h2 className="font-bold text-[#172033]">
              وضعیت سامانه
            </h2>
            <p className="mt-1 text-xs text-gray-400">
              وضعیت کلی پنل مدیریت
            </p>
          </div>
        </div>

        <div className="flex items-center gap-3 rounded-xl bg-green-50 p-4">
          <CheckCircle2 size={20} className="text-green-600" />
          <div>
            <p className="text-sm font-medium text-green-700">
              پنل مدیریت در دسترس است
            </p>
            <p className="mt-1 text-xs text-green-600">
              برای مشاهده اطلاعات، از بخش‌های مختلف داشبورد استفاده کنید.
            </p>
          </div>
        </div>
      </section>
    </div>
  );
}
