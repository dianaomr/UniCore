
"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import type { ReactNode } from "react";
import {
  BookOpen,
  CalendarDays,
  GraduationCap,
  MapPin,
  RefreshCw,
  Search,
  Users,
  Wifi,
  ClipboardCheck,
  Plus,
  Save,
  X,
} from "lucide-react";

import {
  CourseSection,
  SectionStudent,
  AttendanceSession,
  AttendanceSessionRecord,
  getMyCourseSections,
  getSectionEnrollments,
  getAttendanceSessions,
  createAttendanceSession,
  getAttendanceSessionRecords,
  createAttendanceRecord,
  updateAttendanceRecord,
} from "@/lib/api";

type AttendanceStatus = "present" | "absent" | "late" | "excused";

type AttendanceDraft = {
  status: AttendanceStatus | "";
  note: string;
};

const statusLabels: Record<AttendanceStatus, string> = {
  present: "حاضر",
  absent: "غایب",
  late: "تأخیر",
  excused: "موجه",
};

function getTodayDate() {
  const date = new Date();
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");

  return `${year}-${month}-${day}`;
}

export default function TeachingPage() {
  const [sections, setSections] = useState<CourseSection[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [search, setSearch] = useState("");

  const [selectedSection, setSelectedSection] =
    useState<CourseSection | null>(null);

  const [students, setStudents] = useState<SectionStudent[]>([]);
  const [sessions, setSessions] = useState<AttendanceSession[]>([]);
  const [selectedSession, setSelectedSession] =
    useState<AttendanceSession | null>(null);

  const [records, setRecords] = useState<AttendanceSessionRecord[]>([]);
  const [drafts, setDrafts] = useState<Record<number, AttendanceDraft>>({});

  const [panelLoading, setPanelLoading] = useState(false);
  const [savingStudent, setSavingStudent] = useState<number | null>(null);
  const [creatingSession, setCreatingSession] = useState(false);

  const [sessionDate, setSessionDate] = useState(getTodayDate);
  const [sessionTopic, setSessionTopic] = useState("");

  const [panelError, setPanelError] = useState("");
  const [successMessage, setSuccessMessage] = useState("");

  const loadSections = useCallback(async () => {
    try {
      setLoading(true);
      setError("");

      const data = await getMyCourseSections();
      setSections(data);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "دریافت گروه‌های درسی با مشکل مواجه شد.",
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadSections();
  }, [loadSections]);

  const filteredSections = useMemo(() => {
    const query = search.trim().toLowerCase();

    if (!query) return sections;

    return sections.filter((section) =>
      [
        section.course_code,
        section.course_title,
        section.section_code,
        section.term_code,
        section.location,
        section.delivery_mode,
        section.status,
      ]
        .filter(Boolean)
        .some((value) => String(value).toLowerCase().includes(query)),
    );
  }, [sections, search]);

  const totalCapacity = sections.reduce(
    (total, section) => total + Number(section.capacity || 0),
    0,
  );

  const uniqueCourses = new Set(
    sections.map((section) => section.course_id),
  ).size;

  const loadSessionRecords = useCallback(async (sessionId: number) => {
    const data = await getAttendanceSessionRecords(sessionId);

    setRecords(data);

    const nextDrafts: Record<number, AttendanceDraft> = {};

    data.forEach((record) => {
      nextDrafts[record.student_id] = {
        status: record.status,
        note: record.note || "",
      };
    });

    setDrafts((previous) => {
      const merged = { ...previous };

      Object.entries(nextDrafts).forEach(([studentId, draft]) => {
        merged[Number(studentId)] = draft;
      });

      return merged;
    });
  }, []);

  const selectSection = async (section: CourseSection) => {
    try {
      setSelectedSection(section);
      setSelectedSession(null);
      setStudents([]);
      setSessions([]);
      setRecords([]);
      setDrafts({});
      setPanelError("");
      setSuccessMessage("");
      setPanelLoading(true);

      const [enrollmentData, sessionData] = await Promise.all([
        getSectionEnrollments(section.id),
        getAttendanceSessions(section.id),
      ]);

      // فقط دانشجویان ثبت‌نام‌شده یا تکمیل‌کننده درس
      const activeStudents = enrollmentData.filter(
        (student) =>
          student.status === "enrolled" ||
          student.status === "completed",
      );

      setStudents(activeStudents);
      setSessions(sessionData);

      if (sessionData.length > 0) {
        const firstSession = sessionData[0];

        setSelectedSession(firstSession);
        await loadSessionRecords(firstSession.id);
      } else {
        setSelectedSession(null);
        setRecords([]);

        const initialDrafts: Record<number, AttendanceDraft> = {};

        activeStudents.forEach((student) => {
          initialDrafts[student.student_id] = {
            status: "",
            note: "",
          };
        });

        setDrafts(initialDrafts);
      }
    } catch (err) {
      setPanelError(
        err instanceof Error
          ? err.message
          : "دریافت اطلاعات کلاس با مشکل مواجه شد.",
      );
    } finally {
      setPanelLoading(false);
    }
  };

  const selectSession = async (session: AttendanceSession) => {
    try {
      setSelectedSession(session);
      setPanelError("");
      setSuccessMessage("");
      setPanelLoading(true);

      await loadSessionRecords(session.id);
    } catch (err) {
      setPanelError(
        err instanceof Error
          ? err.message
          : "دریافت سوابق جلسه با مشکل مواجه شد.",
      );
    } finally {
      setPanelLoading(false);
    }
  };

  const handleCreateSession = async () => {
    if (!selectedSection || !sessionDate) return;

    try {
      setCreatingSession(true);
      setPanelError("");
      setSuccessMessage("");

      const newSession = await createAttendanceSession({
        section_id: selectedSection.id,
        session_date: sessionDate,
        topic: sessionTopic.trim() || undefined,
      });

      setSessions((previous) => [newSession, ...previous]);
      setSelectedSession(newSession);
      setRecords([]);

      const initialDrafts: Record<number, AttendanceDraft> = {};

      students.forEach((student) => {
        initialDrafts[student.student_id] = {
          status: "",
          note: "",
        };
      });

      setDrafts(initialDrafts);
      setSessionTopic("");
      setSuccessMessage("جلسه جدید با موفقیت ایجاد شد.");
    } catch (err) {
      setPanelError(
        err instanceof Error
          ? err.message
          : "ایجاد جلسه با مشکل مواجه شد.",
      );
    } finally {
      setCreatingSession(false);
    }
  };

  const updateDraft = (
    studentId: number,
    field: keyof AttendanceDraft,
    value: string,
  ) => {
    setDrafts((previous) => ({
      ...previous,
      [studentId]: {
        status: previous[studentId]?.status || "",
        note: previous[studentId]?.note || "",
        [field]: value,
      },
    }));
  };

  const saveAttendance = async (studentId: number) => {
    if (!selectedSession) return;

    const draft = drafts[studentId];

    if (!draft?.status) {
      setPanelError("لطفاً وضعیت حضور و غیاب دانشجو را انتخاب کنید.");
      return;
    }

    try {
      setSavingStudent(studentId);
      setPanelError("");
      setSuccessMessage("");

      const existingRecord = records.find(
        (record) => record.student_id === studentId,
      );

      const payload = {
        status: draft.status,
        note: draft.note.trim() || undefined,
      };

      if (existingRecord) {
        await updateAttendanceRecord(existingRecord.id, payload);
      } else {
        await createAttendanceRecord({
          session_id: selectedSession.id,
          student_id: studentId,
          ...payload,
        });
      }

      await loadSessionRecords(selectedSession.id);
      setSuccessMessage("حضور و غیاب دانشجو با موفقیت ذخیره شد.");
    } catch (err) {
      setPanelError(
        err instanceof Error
          ? err.message
          : "ذخیره حضور و غیاب با مشکل مواجه شد.",
      );
    } finally {
      setSavingStudent(null);
    }
  };

  const savedRecordCount = records.length;

  return (
    <div className="space-y-8" dir="rtl">
      {/* Header */}
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <div className="flex items-center gap-2">
            <GraduationCap className="text-blue-600" size={25} />
            <h1 className="text-2xl font-bold text-gray-800">
              کلاس‌های من
            </h1>
          </div>

          <p className="mt-2 text-sm text-gray-500">
            مدیریت گروه‌های درسی و ثبت حضور و غیاب دانشجویان
          </p>
        </div>

        <button
          onClick={loadSections}
          disabled={loading}
          className="inline-flex items-center justify-center gap-2 rounded-xl border border-gray-200 bg-white px-4 py-2.5 text-sm font-medium text-gray-600 transition hover:bg-gray-50 disabled:cursor-not-allowed disabled:opacity-50"
        >
          <RefreshCw
            size={17}
            className={loading ? "animate-spin" : ""}
          />
          بروزرسانی
        </button>
      </div>

      {/* Statistics */}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        <StatCard
          title="تعداد گروه‌های درسی"
          value={sections.length}
          icon={<BookOpen size={22} />}
          color="blue"
          loading={loading}
        />

        <StatCard
          title="تعداد دروس اختصاص‌یافته"
          value={uniqueCourses}
          icon={<GraduationCap size={22} />}
          color="purple"
          loading={loading}
        />

        <StatCard
          title="مجموع ظرفیت گروه‌ها"
          value={totalCapacity}
          icon={<Users size={22} />}
          color="green"
          loading={loading}
        />
      </div>

      {/* Sections */}
      <section className="space-y-5">
        <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
          <div>
            <h2 className="text-lg font-bold text-gray-800">
              فهرست گروه‌های درسی
            </h2>
            <p className="mt-1 text-sm text-gray-400">
              {loading
                ? "در حال دریافت اطلاعات..."
                : `${filteredSections.length} گروه از ${sections.length} گروه`}
            </p>
          </div>

          <div className="relative w-full sm:max-w-xs">
            <Search
              size={18}
              className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400"
            />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="جستجوی نام یا کد درس..."
              className="w-full rounded-xl border border-gray-200 bg-white py-2.5 pr-10 pl-4 text-sm text-gray-700 outline-none transition placeholder:text-gray-400 focus:border-blue-400 focus:ring-2 focus:ring-blue-50"
            />
          </div>
        </div>

        {loading ? (
          <div className="flex flex-col items-center justify-center rounded-2xl border border-gray-100 bg-white p-12">
            <RefreshCw className="mb-3 animate-spin text-blue-500" size={28} />
            <p className="text-sm text-gray-500">
              در حال دریافت گروه‌های درسی...
            </p>
          </div>
        ) : error ? (
          <div className="rounded-2xl border border-red-100 bg-red-50 p-8 text-center">
            <p className="text-sm text-red-600">{error}</p>
            <button
              onClick={loadSections}
              className="mt-4 rounded-xl bg-red-600 px-5 py-2.5 text-sm font-medium text-white transition hover:bg-red-700"
            >
              تلاش مجدد
            </button>
          </div>
        ) : sections.length === 0 ? (
          <div className="rounded-2xl border border-gray-100 bg-white p-12 text-center">
            <BookOpen className="mx-auto mb-4 text-gray-300" size={42} />
            <p className="font-semibold text-gray-700">
              گروه درسی‌ای برای شما ثبت نشده است.
            </p>
            <p className="mt-2 text-sm text-gray-400">
              پس از تخصیص گروه درسی، اطلاعات آن در این قسمت نمایش داده می‌شود.
            </p>
          </div>
        ) : filteredSections.length === 0 ? (
          <div className="rounded-2xl border border-gray-100 bg-white p-10 text-center">
            <Search className="mx-auto mb-3 text-gray-300" size={34} />
            <p className="font-medium text-gray-700">
              نتیجه‌ای پیدا نشد.
            </p>
            <p className="mt-2 text-sm text-gray-400">
              عبارت جستجو را تغییر دهید.
            </p>
            <button
              onClick={() => setSearch("")}
              className="mt-4 text-sm font-medium text-blue-600 hover:text-blue-700"
            >
              پاک کردن جستجو
            </button>
          </div>
        ) : (
          <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-3">
            {filteredSections.map((section) => (
              <article
                key={section.id}
                className={`group rounded-2xl border bg-white p-5 shadow-sm transition duration-200 hover:-translate-y-1 hover:shadow-md ${
                  selectedSection?.id === section.id
                    ? "border-blue-400 ring-2 ring-blue-50"
                    : "border-gray-100 hover:border-blue-100"
                }`}
              >
                <div className="mb-5 flex items-start justify-between gap-3">
                  <div className="min-w-0">
                    <p className="text-xs font-semibold tracking-wide text-blue-600">
                      {section.course_code}
                    </p>

                    <h3 className="mt-2 line-clamp-2 text-lg font-bold leading-7 text-gray-800">
                      {section.course_title}
                    </h3>
                  </div>

                  <span className="shrink-0 rounded-lg bg-blue-50 px-3 py-2 text-xs font-bold text-blue-700">
                    گروه {section.section_code}
                  </span>
                </div>

                <div className="space-y-4 border-t border-gray-100 pt-4">
                  <InfoRow
                    icon={<CalendarDays size={17} />}
                    label="نیمسال تحصیلی"
                    value={section.term_code}
                  />

                  <InfoRow
                    icon={<Users size={17} />}
                    label="ظرفیت کلاس"
                    value={`${section.capacity} نفر`}
                  />

                  <InfoRow
                    icon={<MapPin size={17} />}
                    label="محل برگزاری"
                    value={section.location || "تعیین نشده"}
                  />

                  <InfoRow
                    icon={<Wifi size={17} />}
                    label="شیوه برگزاری"
                    value={section.delivery_mode || "تعیین نشده"}
                  />
                </div>

                <div className="mt-5 flex items-center justify-between border-t border-gray-100 pt-4">
                  <span className="text-xs text-gray-400">
                    وضعیت گروه: {section.status}
                  </span>

                  <button
                    onClick={() => void selectSection(section)}
                    className="inline-flex items-center gap-2 rounded-xl bg-blue-600 px-4 py-2.5 text-xs font-semibold text-white transition hover:bg-blue-700"
                  >
                    <ClipboardCheck size={15} />
                    مدیریت حضور و غیاب
                  </button>
                </div>
              </article>
            ))}
          </div>
        )}
      </section>

      {/* Attendance Management */}
      {selectedSection && (
        <section className="space-y-5 rounded-2xl border border-gray-100 bg-white p-5 shadow-sm sm:p-7">
          <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
            <div>
              <div className="flex items-center gap-2">
                <ClipboardCheck className="text-blue-600" size={22} />
                <h2 className="text-lg font-bold text-gray-800">
                  مدیریت حضور و غیاب
                </h2>
              </div>

              <p className="mt-2 text-sm text-gray-500">
                {selectedSection.course_title} - گروه{" "}
                {selectedSection.section_code}
              </p>
            </div>

            <button
              onClick={() => {
                setSelectedSection(null);
                setSelectedSession(null);
              }}
              className="inline-flex items-center gap-2 self-start rounded-xl border border-gray-200 px-3 py-2 text-sm text-gray-500 hover:bg-gray-50"
            >
              <X size={16} />
              بستن
            </button>
          </div>

          {panelError && (
            <div className="rounded-xl border border-red-100 bg-red-50 p-3 text-sm text-red-600">
              {panelError}
            </div>
          )}

          {successMessage && (
            <div className="rounded-xl border border-green-100 bg-green-50 p-3 text-sm text-green-700">
              {successMessage}
            </div>
          )}

          {/* Create Session */}
          <div className="rounded-xl border border-gray-100 bg-gray-50 p-4">
            <h3 className="mb-4 flex items-center gap-2 font-semibold text-gray-700">
              <Plus size={18} className="text-blue-600" />
              ایجاد جلسه جدید
            </h3>

            <div className="grid gap-3 sm:grid-cols-3">
              <div>
                <label className="mb-2 block text-xs font-medium text-gray-500">
                  تاریخ جلسه
                </label>
                <input
                  type="date"
                  value={sessionDate}
                  onChange={(e) => setSessionDate(e.target.value)}
                  className="w-full rounded-xl border border-gray-200 bg-white px-3 py-2.5 text-sm outline-none focus:border-blue-400"
                />
              </div>

              <div>
                <label className="mb-2 block text-xs font-medium text-gray-500">
                  موضوع جلسه (اختیاری)
                </label>
                <input
                  type="text"
                  value={sessionTopic}
                  onChange={(e) => setSessionTopic(e.target.value)}
                  placeholder="مثلاً فصل اول"
                  className="w-full rounded-xl border border-gray-200 bg-white px-3 py-2.5 text-sm outline-none focus:border-blue-400"
                />
              </div>

              <div className="flex items-end">
                <button
                  onClick={() => void handleCreateSession()}
                  disabled={creatingSession || !sessionDate}
                  className="inline-flex w-full items-center justify-center gap-2 rounded-xl bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
                >
                  {creatingSession ? (
                    <RefreshCw size={16} className="animate-spin" />
                  ) : (
                    <Plus size={16} />
                  )}
                  ایجاد جلسه
                </button>
              </div>
            </div>
          </div>

          {panelLoading ? (
            <div className="flex items-center justify-center gap-3 py-10 text-sm text-gray-500">
              <RefreshCw size={20} className="animate-spin text-blue-500" />
              در حال دریافت اطلاعات...
            </div>
          ) : (
            <>
              {/* Sessions */}
              <div>
                <h3 className="mb-3 font-semibold text-gray-700">
                  جلسات ثبت‌شده
                </h3>

                {sessions.length === 0 ? (
                  <p className="rounded-xl bg-gray-50 p-5 text-center text-sm text-gray-400">
                    هنوز جلسه‌ای برای این کلاس ایجاد نشده است.
                  </p>
                ) : (
                  <div className="flex flex-wrap gap-2">
                    {sessions.map((session) => (
                      <button
                        key={session.id}
                        onClick={() => void selectSession(session)}
                        className={`rounded-xl border px-4 py-2.5 text-sm transition ${
                          selectedSession?.id === session.id
                            ? "border-blue-500 bg-blue-50 font-semibold text-blue-700"
                            : "border-gray-200 bg-white text-gray-600 hover:border-blue-200"
                        }`}
                      >
                        <CalendarDays
                          size={15}
                          className="ml-2 inline"
                        />
                        {session.session_date}
                        {session.topic ? ` - ${session.topic}` : ""}
                      </button>
                    ))}
                  </div>
                )}
              </div>

              {/* Students */}
              {selectedSession && (
                <div className="space-y-4">
                  <div className="flex flex-col justify-between gap-2 sm:flex-row sm:items-center">
                    <div>
                      <h3 className="font-semibold text-gray-800">
                        فهرست دانشجویان جلسه
                      </h3>
                      <p className="mt-1 text-xs text-gray-400">
                        وضعیت هر دانشجو را انتخاب و ذخیره کنید.
                      </p>
                    </div>

                    <div className="text-xs text-gray-500">
                      ثبت‌شده: {savedRecordCount} از {students.length}
                    </div>
                  </div>

                  {students.length === 0 ? (
                    <p className="rounded-xl bg-gray-50 p-6 text-center text-sm text-gray-400">
                      دانشجوی ثبت‌نام‌شده‌ای برای این گروه پیدا نشد.
                    </p>
                  ) : (
                    <div className="space-y-3">
                      {students.map((student) => {
                        const draft = drafts[student.student_id] || {
                          status: "",
                          note: "",
                        };

                        const isSaved = records.some(
                          (record) =>
                            record.student_id === student.student_id,
                        );

                        return (
                          <div
                            key={student.student_id}
                            className="grid gap-3 rounded-xl border border-gray-100 p-4 lg:grid-cols-[1.2fr_1fr_1.2fr_auto] lg:items-center"
                          >
                            <div>
                              <p className="font-semibold text-gray-800">
                                {student.student_name}
                              </p>
                              <p className="mt-1 text-xs text-gray-400">
                                شماره دانشجویی: {student.student_number}
                              </p>
                            </div>

                            <div>
                              <label className="mb-1.5 block text-xs text-gray-400">
                                وضعیت حضور
                              </label>
                              <select
                                value={draft.status}
                                onChange={(e) =>
                                  updateDraft(
                                    student.student_id,
                                    "status",
                                    e.target.value,
                                  )
                                }
                                className="w-full rounded-lg border border-gray-200 bg-white px-3 py-2.5 text-sm outline-none focus:border-blue-400"
                              >
                                <option value="">انتخاب وضعیت</option>
                                {(
                                  Object.entries(statusLabels) as [
                                    AttendanceStatus,
                                    string,
                                  ][]
                                ).map(([value, label]) => (
                                  <option key={value} value={value}>
                                    {label}
                                  </option>
                                ))}
                              </select>
                            </div>

                            <div>
                              <label className="mb-1.5 block text-xs text-gray-400">
                                توضیحات (اختیاری)
                              </label>
                              <input
                                type="text"
                                value={draft.note}
                                onChange={(e) =>
                                  updateDraft(
                                    student.student_id,
                                    "note",
                                    e.target.value,
                                  )
                                }
                                placeholder="توضیحات..."
                                className="w-full rounded-lg border border-gray-200 px-3 py-2.5 text-sm outline-none focus:border-blue-400"
                              />
                            </div>

                            <div className="flex items-center gap-2">
                              <button
                                onClick={() =>
                                  void saveAttendance(student.student_id)
                                }
                                disabled={
                                  savingStudent === student.student_id ||
                                  !draft.status
                                }
                                className="inline-flex flex-1 items-center justify-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
                              >
                                {savingStudent === student.student_id ? (
                                  <RefreshCw
                                    size={15}
                                    className="animate-spin"
                                  />
                                ) : (
                                  <Save size={15} />
                                )}
                                {isSaved ? "ویرایش" : "ثبت"}
                              </button>
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  )}
                </div>
              )}
            </>
          )}
        </section>
      )}
    </div>
  );
}

function StatCard({
  title,
  value,
  icon,
  color,
  loading,
}: {
  title: string;
  value: number;
  icon: ReactNode;
  color: "blue" | "purple" | "green";
  loading: boolean;
}) {
  const styles = {
    blue: "bg-blue-50 text-blue-600",
    purple: "bg-purple-50 text-purple-600",
    green: "bg-green-50 text-green-600",
  };

  return (
    <div className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
      <div className="flex items-center justify-between">
        <p className="text-sm text-gray-500">{title}</p>
        <div className={`rounded-xl p-2.5 ${styles[color]}`}>
          {icon}
        </div>
      </div>

      <p className="mt-4 text-3xl font-bold tabular-nums text-gray-800">
        {loading ? "..." : value.toLocaleString("fa-IR")}
      </p>
    </div>
  );
}

function InfoRow({
  icon,
  label,
  value,
}: {
  icon: ReactNode;
  label: string;
  value: string | number;
}) {
  return (
    <div className="flex items-center justify-between gap-3 text-sm">
      <div className="flex shrink-0 items-center gap-2 text-gray-400">
        {icon}
        <span>{label}</span>
      </div>

      <span className="truncate font-medium text-gray-700">
        {value}
      </span>
    </div>
  );
}
