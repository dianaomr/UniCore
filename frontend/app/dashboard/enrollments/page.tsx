"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import {
  BookOpen,
  CheckCircle2,
  ClipboardList,
  GraduationCap,
  RefreshCw,
  Search,
  ShieldAlert,
  Users,
} from "lucide-react";

import {
  Course,
  CourseSection,
  Enrollment,
  getCourses,
  getCourseSections,
  getMyEnrollments,
  checkCourseEligibility,
  registerForSection,
  dropMyEnrollment,
} from "@/lib/api";

interface Prerequisite {
  id: number;
  course_code: string;
  title_fa: string;
  title_en: string;
  pass_mark: number;
  is_passed: boolean;
}

interface EligibilityResult {
  eligible: boolean;
  prerequisites: Prerequisite[];
  missing_prerequisites: Prerequisite[];
}

export default function EnrollmentsPage() {
  const [sections, setSections] = useState<CourseSection[]>([]);
  const [courses, setCourses] = useState<Course[]>([]);
  const [enrollments, setEnrollments] = useState<Enrollment[]>([]);
  const [search, setSearch] = useState("");

  const [eligibility, setEligibility] = useState<
    Record<number, EligibilityResult>
  >({});

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [actionError, setActionError] = useState("");
  const [success, setSuccess] = useState("");
  const [checkingCourse, setCheckingCourse] = useState<number | null>(null);
  const [registeringSection, setRegisteringSection] = useState<number | null>(
    null,
  );
  const [droppingEnrollment, setDroppingEnrollment] = useState<number | null>(
    null,
  );
  const [reload, setReload] = useState(0);

  const loadData = useCallback(async () => {
    try {
      setLoading(true);
      setError("");

      const [sectionsData, coursesData, enrollmentsData] = await Promise.all([
        getCourseSections(),
        getCourses(),
        getMyEnrollments(),
      ]);

      setSections(sectionsData);
      setCourses(coursesData);
      setEnrollments(enrollmentsData);
      setEligibility({});
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "دریافت اطلاعات انتخاب واحد ناموفق بود.",
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData, reload]);

  const activeCourseIds = useMemo(
    () =>
      new Set(
        courses.filter((course) => course.is_active).map((course) => course.id),
      ),
    [courses],
  );

  const filteredSections = useMemo(() => {
    const searchValue = search.trim().toLowerCase();

    return sections.filter((section) => {
      return (
        section.course_code.toLowerCase().includes(searchValue) ||
        section.course_title.toLowerCase().includes(searchValue) ||
        section.section_code.toLowerCase().includes(searchValue)
      );
    });
  }, [sections, search]);

  const enrolledCount = enrollments.filter(
    (item) => item.status === "enrolled",
  ).length;

  async function handleCheckEligibility(courseId: number) {
    try {
      setActionError("");
      setSuccess("");
      setCheckingCourse(courseId);

      const result = (await checkCourseEligibility(
        courseId,
      )) as unknown as EligibilityResult;

      setEligibility((previous) => ({
        ...previous,
        [courseId]: result,
      }));
    } catch (err) {
      setActionError(
        err instanceof Error
          ? err.message
          : "بررسی پیش‌نیازهای درس ناموفق بود.",
      );
    } finally {
      setCheckingCourse(null);
    }
  }

  async function handleRegister(section: CourseSection) {
    try {
      setActionError("");
      setSuccess("");

      if (section.status !== "open") {
        setActionError("ثبت‌نام در این گروه درسی باز نیست.");
        return;
      }

      if (!activeCourseIds.has(section.course_id)) {
        setActionError("این درس در حال حاضر فعال نیست.");
        return;
      }

      const alreadyEnrolled = enrollments.some(
        (item) =>
          item.course_code === section.course_code &&
          item.status === "enrolled",
      );

      if (alreadyEnrolled) {
        setActionError("این درس را قبلاً اخذ کرده‌اید.");
        return;
      }

      setRegisteringSection(section.id);

      const result = (await checkCourseEligibility(
        section.course_id,
      )) as unknown as EligibilityResult;

      setEligibility((previous) => ({
        ...previous,
        [section.course_id]: result,
      }));

      if (!result.eligible) {
        setActionError(
          "برای ثبت‌نام در این درس، ابتدا باید تمام پیش‌نیازهای آن را بگذرانید.",
        );
        return;
      }

      const newEnrollment = await registerForSection(section.id);

      setEnrollments((previous) => [...previous, newEnrollment]);
      setSuccess(`ثبت‌نام در درس ${section.course_title} با موفقیت انجام شد.`);
    } catch (err) {
      setActionError(
        err instanceof Error
          ? err.message
          : "ثبت‌نام در گروه درسی ناموفق بود.",
      );
    } finally {
      setRegisteringSection(null);
    }
  }

  async function handleDrop(enrollment: Enrollment) {
    if (enrollment.status !== "enrolled") return;

    const confirmed = window.confirm(
      `آیا از حذف درس ${enrollment.course_title} مطمئن هستید؟`,
    );

    if (!confirmed) return;

    try {
      setActionError("");
      setSuccess("");
      setDroppingEnrollment(enrollment.id);

      const updatedEnrollment = await dropMyEnrollment(enrollment.id);

      setEnrollments((current) =>
        current.map((item) =>
          item.id === enrollment.id ? updatedEnrollment : item,
        ),
      );

      setSuccess(`درس ${enrollment.course_title} با موفقیت حذف شد.`);
    } catch (err) {
      setActionError(
        err instanceof Error ? err.message : "حذف درس ناموفق بود.",
      );
    } finally {
      setDroppingEnrollment(null);
    }
  }

  return (
    <div className="p-5 md:p-9">
      <div className="mb-8">
        <h1 className="text-2xl font-bold">انتخاب واحد</h1>
        <p className="mt-2 text-sm text-gray-400">
          مشاهده گروه‌های درسی، بررسی پیش‌نیازها و ثبت‌نام دروس
        </p>
      </div>

      <div className="mb-6 grid gap-4 sm:grid-cols-3">
        <div className="rounded-2xl border border-[var(--border)] bg-white p-5">
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-500">گروه‌های ارائه‌شده</span>
            <BookOpen className="text-blue-600" size={21} />
          </div>
          <p className="mt-4 text-2xl font-bold">
            {loading ? "..." : sections.length}
          </p>
        </div>

        <div className="rounded-2xl border border-[var(--border)] bg-white p-5">
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-500">دروس اخذشده</span>
            <GraduationCap className="text-blue-600" size={21} />
          </div>
          <p className="mt-4 text-2xl font-bold">
            {loading ? "..." : enrolledCount}
          </p>
        </div>

        <div className="rounded-2xl border border-[var(--border)] bg-white p-5">
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-500">گروه‌های قابل ثبت‌نام</span>
            <Users className="text-blue-600" size={21} />
          </div>
          <p className="mt-4 text-2xl font-bold">
            {loading
              ? "..."
              : sections.filter(
                  (section) =>
                    section.status === "open" &&
                    activeCourseIds.has(section.course_id),
                ).length}
          </p>
        </div>
      </div>

      {actionError && (
        <div className="mb-5 flex items-start gap-3 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
          <ShieldAlert size={19} className="mt-0.5 shrink-0" />
          <p>{actionError}</p>
        </div>
      )}

      {success && (
        <div className="mb-5 flex items-start gap-3 rounded-xl border border-green-200 bg-green-50 p-4 text-sm text-green-700">
          <CheckCircle2 size={19} className="mt-0.5 shrink-0" />
          <p>{success}</p>
        </div>
      )}

      <div className="mb-8 rounded-2xl border border-[var(--border)] bg-white">
        <div className="flex flex-col gap-4 border-b border-[var(--border)] p-5 md:flex-row md:items-center md:justify-between">
          <div>
            <h2 className="font-bold">گروه‌های درسی</h2>
            <p className="mt-1 text-xs text-gray-400">
              {loading
                ? "در حال دریافت اطلاعات..."
                : `${filteredSections.length} گروه درسی یافت شد`}
            </p>
          </div>

          <div className="flex flex-col gap-3 sm:flex-row">
            <div className="flex items-center gap-2 rounded-xl border border-[var(--border)] px-3 py-2.5">
              <Search size={18} className="text-gray-400" />
              <input
                value={search}
                onChange={(event) => setSearch(event.target.value)}
                placeholder="جست‌وجوی نام یا کد درس..."
                className="w-full bg-transparent text-sm outline-none sm:w-56"
              />
            </div>

            <button
              type="button"
              onClick={() => setReload((value) => value + 1)}
              disabled={loading}
              className="flex items-center justify-center gap-2 rounded-xl border border-[var(--border)] px-3 py-2.5 text-sm transition hover:bg-gray-50 disabled:opacity-50"
            >
              <RefreshCw size={16} />
              بروزرسانی
            </button>
          </div>
        </div>

        {error && (
          <div className="m-5 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
            <p>{error}</p>
            <button
              type="button"
              onClick={() => setReload((value) => value + 1)}
              className="mt-3 font-medium underline"
            >
              تلاش مجدد
            </button>
          </div>
        )}

        <div className="space-y-4 p-5">
          {loading ? (
            <div className="py-12 text-center text-sm text-gray-400">
              در حال دریافت گروه‌های درسی...
            </div>
          ) : !error && filteredSections.length === 0 ? (
            <div className="py-12 text-center text-sm text-gray-400">
              گروه درسی‌ای با این مشخصات پیدا نشد.
            </div>
          ) : (
            filteredSections.map((section) => {
              const courseEligibility = eligibility[section.course_id];
              const isEnrolled = enrollments.some(
                (item) =>
                  item.course_code === section.course_code &&
                  item.status === "enrolled",
              );
              const isActive = activeCourseIds.has(section.course_id);
              const isOpen = section.status === "open";

              return (
                <div
                  key={section.id}
                  className="rounded-xl border border-[var(--border)] p-4 transition hover:border-blue-200"
                >
                  <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
                    <div className="min-w-0">
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="font-semibold text-[#3659d9]">
                          {section.course_code}
                        </span>
                        <span className="rounded-lg bg-gray-100 px-2.5 py-1 text-xs text-gray-600">
                          گروه {section.section_code}
                        </span>
                        <span
                          className={`rounded-lg px-2.5 py-1 text-xs ${
                            isOpen
                              ? "bg-green-50 text-green-700"
                              : "bg-gray-100 text-gray-500"
                          }`}
                        >
                          {isOpen ? "ثبت‌نام باز" : "ثبت‌نام بسته"}
                        </span>
                      </div>

                      <h3 className="mt-3 font-bold">
                        {section.course_title}
                      </h3>

                      <div className="mt-3 flex flex-wrap gap-x-5 gap-y-2 text-xs text-gray-500">
                        <span>ترم: {section.term_code}</span>
                        <span>ظرفیت: {section.capacity} نفر</span>
                        <span>شیوه ارائه: {section.delivery_mode}</span>
                        {section.location && (
                          <span>محل برگزاری: {section.location}</span>
                        )}
                        {section.employee_number && (
                          <span>شماره استاد: {section.employee_number}</span>
                        )}
                      </div>
                    </div>

                    <div className="flex flex-wrap gap-2">
                      <button
                        type="button"
                        onClick={() =>
                          handleCheckEligibility(section.course_id)
                        }
                        disabled={checkingCourse === section.course_id}
                        className="rounded-xl border border-[var(--border)] px-4 py-2.5 text-sm transition hover:bg-gray-50 disabled:opacity-50"
                      >
                        {checkingCourse === section.course_id
                          ? "در حال بررسی..."
                          : "بررسی پیش‌نیاز"}
                      </button>

                      <button
                        type="button"
                        onClick={() => handleRegister(section)}
                        disabled={
                          registeringSection === section.id ||
                          !isOpen ||
                          !isActive ||
                          isEnrolled
                        }
                        className="rounded-xl bg-[#3659d9] px-4 py-2.5 text-sm font-medium text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-40"
                      >
                        {registeringSection === section.id
                          ? "در حال ثبت‌نام..."
                          : isEnrolled
                            ? "اخذ شده"
                            : !isActive
                              ? "درس غیرفعال"
                              : !isOpen
                                ? "ثبت‌نام بسته"
                                : "ثبت‌نام"}
                      </button>
                    </div>
                  </div>

                  {courseEligibility && (
                    <div className="mt-4 rounded-xl bg-gray-50 p-4">
                      <div className="mb-3 flex items-center gap-2">
                        {courseEligibility.eligible ? (
                          <CheckCircle2
                            size={18}
                            className="text-green-600"
                          />
                        ) : (
                          <ShieldAlert
                            size={18}
                            className="text-red-600"
                          />
                        )}

                        <span
                          className={`text-sm font-semibold ${
                            courseEligibility.eligible
                              ? "text-green-700"
                              : "text-red-700"
                          }`}
                        >
                          {courseEligibility.eligible
                            ? "تمام پیش‌نیازها گذرانده شده‌اند."
                            : "برخی پیش‌نیازها گذرانده نشده‌اند."}
                        </span>
                      </div>

                      {courseEligibility.prerequisites.length === 0 ? (
                        <p className="text-xs text-gray-500">
                          این درس پیش‌نیاز ندارد.
                        </p>
                      ) : (
                        <div className="space-y-2">
                          {courseEligibility.prerequisites.map(
                            (prerequisite) => (
                              <div
                                key={prerequisite.id}
                                className="flex flex-wrap items-center justify-between gap-2 text-xs"
                              >
                                <span className="text-gray-600">
                                  {prerequisite.course_code} -{" "}
                                  {prerequisite.title_fa}
                                </span>

                                <span
                                  className={
                                    prerequisite.is_passed
                                      ? "text-green-700"
                                      : "text-red-600"
                                  }
                                >
                                  {prerequisite.is_passed
                                    ? "گذرانده شده"
                                    : "گذرانده نشده"}
                                </span>
                              </div>
                            ),
                          )}
                        </div>
                      )}
                    </div>
                  )}
                </div>
              );
            })
          )}
        </div>
      </div>

      <div className="rounded-2xl border border-[var(--border)] bg-white">
        <div className="flex items-center gap-3 border-b border-[var(--border)] p-5">
          <ClipboardList className="text-blue-600" size={21} />
          <div>
            <h2 className="font-bold">دروس اخذشده من</h2>
            <p className="mt-1 text-xs text-gray-400">
              فهرست ثبت‌نام‌های فعلی و سوابق حذف دروس شما
            </p>
          </div>
        </div>

        {loading ? (
          <div className="p-8 text-center text-sm text-gray-400">
            در حال دریافت اطلاعات...
          </div>
        ) : enrollments.length === 0 ? (
          <div className="p-8 text-center text-sm text-gray-400">
            هنوز درسی اخذ نکرده‌اید.
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[760px] text-right text-sm">
              <thead className="bg-gray-50 text-gray-500">
                <tr>
                  <th className="px-5 py-4 font-medium">کد درس</th>
                  <th className="px-5 py-4 font-medium">نام درس</th>
                  <th className="px-5 py-4 font-medium">گروه</th>
                  <th className="px-5 py-4 font-medium">ترم</th>
                  <th className="px-5 py-4 font-medium">وضعیت</th>
                  <th className="px-5 py-4 font-medium">عملیات</th>
                </tr>
              </thead>

              <tbody>
                {enrollments.map((enrollment) => (
                  <tr
                    key={enrollment.id}
                    className="border-t border-[var(--border)]"
                  >
                    <td className="px-5 py-4 font-medium text-[#3659d9]">
                      {enrollment.course_code}
                    </td>

                    <td className="px-5 py-4">{enrollment.course_title}</td>

                    <td className="px-5 py-4">{enrollment.section_code}</td>

                    <td className="px-5 py-4">{enrollment.term_code}</td>

                    <td className="px-5 py-4">
                      <span
                        className={`rounded-lg px-3 py-1.5 text-xs ${
                          enrollment.status === "enrolled"
                            ? "bg-green-50 text-green-700"
                            : enrollment.status === "dropped"
                              ? "bg-gray-100 text-gray-600"
                              : "bg-blue-50 text-blue-700"
                        }`}
                      >
                        {enrollment.status === "enrolled"
                          ? "اخذ شده"
                          : enrollment.status === "dropped"
                            ? "حذف شده"
                            : enrollment.status === "completed"
                              ? "تکمیل شده"
                              : enrollment.status === "withdrawn"
                                ? "انصراف داده شده"
                                : enrollment.status}
                      </span>
                    </td>

                    <td className="px-5 py-4">
                      {enrollment.status === "enrolled" ? (
                        <button
                          type="button"
                          onClick={() => handleDrop(enrollment)}
                          disabled={droppingEnrollment === enrollment.id}
                          className="rounded-lg border border-red-200 px-3 py-1.5 text-sm text-red-600 transition hover:bg-red-50 disabled:cursor-not-allowed disabled:opacity-50"
                        >
                          {droppingEnrollment === enrollment.id
                            ? "در حال حذف..."
                            : "حذف درس"}
                        </button>
                      ) : (
                        <span className="text-sm text-gray-400">—</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
