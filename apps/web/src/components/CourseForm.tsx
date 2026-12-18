import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import type { FormEvent } from "react";

import { createCourse, updateCourse } from "@/api/revisions";
import type { CoursePayload, CourseResponse } from "@/api/generated/types.gen";

import { ScheduleFields } from "./ScheduleFields";
import type { ScheduleValue } from "./ScheduleFields";

const DEFAULT_SCHEDULE: ScheduleValue = {
  mode: "exact",
  exactDays: "1, 3, 7, 14, 30",
  reminderCount: 5,
};

const today = () => new Date().toISOString().slice(0, 10);

type CourseFormProps = {
  course?: CourseResponse;
  onSaved: () => void;
  onCancel: () => void;
};

export const CourseForm = ({ course, onSaved, onCancel }: CourseFormProps) => {
  const queryClient = useQueryClient();
  const [title, setTitle] = useState(course?.title ?? "");
  const [content, setContent] = useState(course?.content ?? "");
  const [startDate, setStartDate] = useState(course?.start_date ?? today());
  const [useGlobalSchedule, setUseGlobalSchedule] = useState(
    course?.use_global_schedule ?? true
  );
  const [schedule, setSchedule] = useState<ScheduleValue>(() => {
    if (!course || course.use_global_schedule) {
      return DEFAULT_SCHEDULE;
    }
    return {
      mode: course.schedule_mode ?? "exact",
      exactDays: course.exact_days?.join(", ") ?? DEFAULT_SCHEDULE.exactDays,
      reminderCount: course.reminder_count ?? DEFAULT_SCHEDULE.reminderCount,
    };
  });
  const [error, setError] = useState<string | null>(null);

  const mutation = useMutation({
    mutationFn: (payload: CoursePayload) =>
      course ? updateCourse(course.id, payload) : createCourse(payload),
    onSuccess: async () => {
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ["courses"] }),
        queryClient.invalidateQueries({ queryKey: ["dashboard"] }),
        queryClient.invalidateQueries({ queryKey: ["notifications"] }),
      ]);
      onSaved();
    },
    onError: (reason) => {
      setError(reason instanceof Error ? reason.message : "La sauvegarde a échoué.");
    },
  });

  const submit = (event: FormEvent) => {
    event.preventDefault();
    setError(null);
    const exactDays = schedule.exactDays
      .split(",")
      .map((part) => part.trim())
      .filter(Boolean)
      .map(Number);
    if (
      !useGlobalSchedule &&
      schedule.mode === "exact" &&
      exactDays.some((day) => !Number.isInteger(day) || day <= 0)
    ) {
      setError("Les jours doivent être des nombres entiers supérieurs à 0.");
      return;
    }
    const payload: CoursePayload = {
      title,
      content,
      start_date: startDate,
      use_global_schedule: useGlobalSchedule,
      schedule_mode: useGlobalSchedule ? null : schedule.mode,
      exact_days:
        !useGlobalSchedule && schedule.mode === "exact" ? exactDays : null,
      reminder_count:
        !useGlobalSchedule && schedule.mode === "count"
          ? schedule.reminderCount
          : null,
    };
    mutation.mutate(payload);
  };

  return (
    <form className="grid gap-4 rounded border p-4" onSubmit={submit}>
      <h2 className="text-xl font-semibold">
        {course ? "Modifier le cours" : "Nouveau cours"}
      </h2>
      <label className="grid gap-1 text-sm" htmlFor="course-title">
        <span>Titre</span>
        <input
          id="course-title"
          className="rounded border px-3 py-2"
          value={title}
          onChange={(event) => setTitle(event.target.value)}
          required
        />
      </label>
      <label className="grid gap-1 text-sm" htmlFor="course-content">
        <span>Contenu</span>
        <textarea
          id="course-content"
          className="rounded border px-3 py-2"
          value={content}
          onChange={(event) => setContent(event.target.value)}
          rows={5}
          required
        />
      </label>
      <label className="grid gap-1 text-sm" htmlFor="course-start-date">
        <span>Date de départ (J0)</span>
        <input
          id="course-start-date"
          className="rounded border px-3 py-2"
          type="date"
          value={startDate}
          onChange={(event) => setStartDate(event.target.value)}
          required
        />
      </label>
      <label className="flex items-center gap-2 text-sm">
        <input
          type="checkbox"
          checked={useGlobalSchedule}
          onChange={(event) => setUseGlobalSchedule(event.target.checked)}
        />
        <span>Utiliser la séquence globale</span>
      </label>
      {!useGlobalSchedule && (
        <ScheduleFields
          idPrefix="course-schedule"
          value={schedule}
          onChange={setSchedule}
        />
      )}
      {error && <p className="text-sm text-red-600">{error}</p>}
      <div className="flex gap-2">
        <button
          className="rounded bg-black px-4 py-2 text-white"
          type="submit"
          disabled={mutation.isPending}
        >
          {mutation.isPending ? "Enregistrement…" : "Enregistrer"}
        </button>
        <button className="rounded border px-4 py-2" type="button" onClick={onCancel}>
          Annuler
        </button>
      </div>
    </form>
  );
};
