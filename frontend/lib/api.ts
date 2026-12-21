
const API_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

const TOKEN_KEY = "unicore_access_token";

export interface User {
  id: number;
  email: string;
  full_name: string;
  phone: string | null;
  preferred_locale: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
  roles: string[];
}

export interface Student {
  id: number;
  user_id: number;
  program_id: number;
  department_id: number;
  student_number: string;
  entry_year: number;
  status: string;
  full_name: string;
  email: string;
}

export interface Instructor {
  id: number;
  user_id: number;
  department_id: number;
  employee_number: string;
  academic_rank: string | null;
  hired_at: string | null;
  full_name: string;
  email: string;
}

export interface Course {
  id: number;
  department_id: number;
  department_name: string;
  course_code: string;
  title_fa: string;
  title_en: string;
  credits: number;
  pass_mark: number;
  description_fa: string | null;
  description_en: string | null;
  is_active: boolean;
}

export interface CourseSection {
  id: number;
  course_id: number;
  term_id: number;
  instructor_id: number | null;
  section_code: string;
  capacity: number;
  delivery_mode: string;
  location: string | null;
  status: string;
  course_code: string;
  course_title: string;
  term_code: string;
  employee_number: string | null;
}

export interface Enrollment {
  id: number;
  student_id: number;
  section_id: number;
  enrolled_at: string;
  status: string;
  final_score: number | null;
  letter_grade: string | null;
  course_code: string;
  course_title: string;
  section_code: string;
  term_code: string;
}

export interface SectionStudent {
  id: number;
  student_id: number;
  section_id: number;
  enrolled_at: string;
  status: string;
  student_number: string;
  student_name: string;
}

export interface ScheduleMeeting {
  enrollment_id: number;
  student_id: number;
  section_id: number;
  enrollment_status: string;
  course_code: string;
  course_title: string;
  section_code: string;
  term_code: string;
  meeting_id: number;
  day_of_week: number;
  starts_at: string;
  ends_at: string;
  room: string | null;
}


export interface AttendanceRecord {
  id: number;
  session_id: number;
  student_id: number;
  status: "present" | "absent" | "late" | "excused";
  note: string | null;
  session_date: string;
  topic: string | null;
  course_code: string;
  course_title: string;
}

export interface AttendanceSession {
  id: number;
  section_id: number;
  session_date: string;
  topic: string | null;
}

export interface AttendanceSessionRecord {
  id: number;
  session_id: number;
  student_id: number;
  status: "present" | "absent" | "late" | "excused";
  note: string | null;
}

export interface CourseEligibility {
  [key: string]: unknown;
}


export interface DashboardResponse {
  role: "admin" | "department_manager" | "instructor" | "student";
  stats: Record<string, number>;
}


interface LoginResponse {
  access_token: string;
  token_type: string;
}

function getAuthHeaders(): HeadersInit {
  const token = getToken();

  if (!token) {
    throw new Error("لطفاً ابتدا وارد شوید.");
  }

  return {
    Authorization: `Bearer ${token}`,
  };
}

export function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem(TOKEN_KEY);
}

export function saveToken(token: string): void {
  localStorage.setItem(TOKEN_KEY, token);
}

export function removeToken(): void {
  localStorage.removeItem(TOKEN_KEY);
}

export async function login(
  email: string,
  password: string,
): Promise<void> {
  const response = await fetch(`${API_URL}/auth/login`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ email, password }),
  });

  if (!response.ok) {
    throw new Error(
      response.status === 401
        ? "ایمیل یا رمز عبور اشتباه است."
        : "ورود ناموفق بود. دوباره تلاش کنید.",
    );
  }

  const data: LoginResponse = await response.json();
  saveToken(data.access_token);
}

export async function getCurrentUser(): Promise<User> {
  const response = await fetch(`${API_URL}/auth/me`, {
    headers: getAuthHeaders(),
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error("نشست کاربری معتبر نیست.");
  }

  return response.json();
}

export async function getCourses(): Promise<Course[]> {
  const response = await fetch(`${API_URL}/courses?limit=100`, {
    headers: getAuthHeaders(),
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error("دریافت فهرست دروس با مشکل مواجه شد.");
  }

  return response.json();
}

export async function getStudents(): Promise<Student[]> {
  const response = await fetch(`${API_URL}/students?limit=100`, {
    headers: getAuthHeaders(),
    cache: "no-store",
  });

  if (!response.ok) {
    const data = await response.json().catch(() => null);
    throw new Error(
      data?.detail || "دریافت فهرست دانشجویان با مشکل مواجه شد.",
    );
  }

  return response.json();
}

export async function getInstructors(): Promise<Instructor[]> {
  const response = await fetch(`${API_URL}/instructors?limit=100`, {
    headers: getAuthHeaders(),
    cache: "no-store",
  });

  if (!response.ok) {
    const data = await response.json().catch(() => null);
    throw new Error(
      data?.detail || "دریافت فهرست استادان با مشکل مواجه شد.",
    );
  }

  return response.json();
}

export async function getCourseSections(): Promise<CourseSection[]> {
  const response = await fetch(`${API_URL}/course-sections?limit=100`, {
    headers: getAuthHeaders(),
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error("دریافت گروه‌های درسی با مشکل مواجه شد.");
  }

  return response.json();
}

export async function getMyCourseSections(): Promise<CourseSection[]> {
  const response = await fetch(`${API_URL}/course-sections/me?limit=100`, {
    headers: getAuthHeaders(),
    cache: "no-store",
  });

  if (!response.ok) {
    const data = await response.json().catch(() => null);
    throw new Error(
      data?.detail || "دریافت گروه‌های درسی استاد با مشکل مواجه شد.",
    );
  }

  return response.json();
}

function getJsonAuthHeaders(): Headers {
  const headers = new Headers(getAuthHeaders());
  headers.set("Content-Type", "application/json");
  return headers;
}

async function getApiError(response: Response, fallback: string): Promise<string> {
  const data = await response.json().catch(() => null);
  return data?.detail || fallback;
}

export async function getSectionEnrollments(
  sectionId: number,
): Promise<SectionStudent[]> {
  const response = await fetch(
    `${API_URL}/enrollments/section/${sectionId}?limit=100`,
    { headers: getAuthHeaders(), cache: "no-store" },
  );

  if (!response.ok) {
    throw new Error(
      await getApiError(response, "دریافت دانشجویان کلاس ناموفق بود."),
    );
  }

  return response.json();
}

export async function getAttendanceSessions(
  sectionId: number,
): Promise<AttendanceSession[]> {
  const response = await fetch(
    `${API_URL}/attendance/sections/${sectionId}/sessions`,
    { headers: getAuthHeaders(), cache: "no-store" },
  );

  if (!response.ok) {
    throw new Error(
      await getApiError(response, "دریافت جلسات حضور و غیاب ناموفق بود."),
    );
  }

  return response.json();
}

export async function createAttendanceSession(payload: {
  section_id: number;
  session_date: string;
  topic?: string;
}): Promise<AttendanceSession> {
  const response = await fetch(`${API_URL}/attendance/sessions`, {
    method: "POST",
    headers: getJsonAuthHeaders(),
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    throw new Error(
      await getApiError(response, "ایجاد جلسه حضور و غیاب ناموفق بود."),
    );
  }

  return response.json();
}

export async function getAttendanceSessionRecords(
  sessionId: number,
): Promise<AttendanceSessionRecord[]> {
  const response = await fetch(
    `${API_URL}/attendance/sessions/${sessionId}/records`,
    { headers: getAuthHeaders(), cache: "no-store" },
  );

  if (!response.ok) {
    throw new Error(
      await getApiError(response, "دریافت سوابق جلسه ناموفق بود."),
    );
  }

  return response.json();
}

export async function createAttendanceRecord(payload: {
  session_id: number;
  student_id: number;
  status: AttendanceSessionRecord["status"];
  note?: string;
}): Promise<AttendanceSessionRecord> {
  const response = await fetch(`${API_URL}/attendance/records`, {
    method: "POST",
    headers: getJsonAuthHeaders(),
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    throw new Error(
      await getApiError(response, "ثبت حضور و غیاب ناموفق بود."),
    );
  }

  return response.json();
}

export async function updateAttendanceRecord(
  recordId: number,
  payload: {
    status: AttendanceSessionRecord["status"];
    note?: string;
  },
): Promise<AttendanceSessionRecord> {
  const response = await fetch(`${API_URL}/attendance/records/${recordId}`, {
    method: "PATCH",
    headers: getJsonAuthHeaders(),
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    throw new Error(
      await getApiError(response, "ویرایش حضور و غیاب ناموفق بود."),
    );
  }

  return response.json();
}

export async function getMyEnrollments(): Promise<Enrollment[]> {
  const response = await fetch(`${API_URL}/enrollments/me?limit=100`, {
    headers: getAuthHeaders(),
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error("دریافت دروس اخذشده با مشکل مواجه شد.");
  }

  return response.json();
}


export async function getMySchedule(): Promise<ScheduleMeeting[]> {
  const response = await fetch(`${API_URL}/enrollments/me/schedule`, {
    headers: getAuthHeaders(),
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error("دریافت برنامه هفتگی با مشکل مواجه شد.");
  }

  return response.json();
}


export async function getMyAttendance(): Promise<AttendanceRecord[]> {
  const response = await fetch(`${API_URL}/attendance/me?limit=100`, {
    headers: getAuthHeaders(),
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error("دریافت سوابق حضور و غیاب با مشکل مواجه شد.");
  }

  return response.json();
}


export async function registerForSection(
  sectionId: number,
): Promise<Enrollment> {
  const response = await fetch(
    `${API_URL}/enrollments/?section_id=${sectionId}`,
    {
      method: "POST",
      headers: getAuthHeaders(),
    },
  );

  if (!response.ok) {
    const data = await response.json().catch(() => null);
    throw new Error(
      data?.detail || "ثبت‌نام در گروه درسی انجام نشد.",
    );
  }

  return response.json();
}

export async function dropMyEnrollment(
  enrollmentId: number
): Promise<Enrollment> {
  const response = await fetch(
    `${API_URL}/enrollments/me/${enrollmentId}/drop`,
    {
      method: "POST",
      headers: getAuthHeaders(),
    }
  );

  if (!response.ok) {
    const error = await response.json().catch(() => null);
    throw new Error(
      error?.detail || "حذف درس با مشکل مواجه شد."
    );
  }

  return response.json();
}

export async function checkCourseEligibility(
  courseId: number,
): Promise<CourseEligibility> {
  const response = await fetch(
    `${API_URL}/courses/${courseId}/eligibility`,
    {
      headers: getAuthHeaders(),
      cache: "no-store",
    },
  );

  if (!response.ok) {
    const data = await response.json().catch(() => null);
    throw new Error(
      data?.detail || "بررسی پیش‌نیازهای درس انجام نشد.",
    );
  }

  return response.json();
}

export async function getDashboardStats(): Promise<DashboardResponse> {
  const response = await fetch(`${API_URL}/dashboard/stats`, {
    headers: getAuthHeaders(),
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error("دریافت آمار داشبورد با مشکل مواجه شد.");
  }

  return response.json();
}
