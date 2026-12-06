import { useSummary } from "./learning";

/** What the app nav shows about the student: streak, today's minutes, plan line. */
export type StudentSummary = {
  streakDays: number;
  todayMinutes: number;
  goalMinutes: number;
  plan: string;
  examLine: string;
  unread: number;
};

export function useStudentSummary(enabled = true): StudentSummary {
  const { data } = useSummary(enabled);
  return {
    streakDays: data?.streak ?? 0,
    todayMinutes: data?.today_minutes ?? 0,
    goalMinutes: data?.goal_minutes ?? 30,
    plan: "Free plan",
    examLine: data?.test_date
      ? `${data.exam_label} ${new Date(`${data.test_date}T12:00:00`).toLocaleDateString("en-US", { month: "short", day: "numeric" })}`
      : data?.exam_label ?? "",
    unread: data?.unread ?? 0,
  };
}
