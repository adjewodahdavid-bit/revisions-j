import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";

import { deleteCourse, fetchCourses } from "@/api/revisions";
import type { CourseResponse } from "@/api/generated/types.gen";
import { formatDate } from "@/date";

import { CourseForm } from "./CourseForm";
import { RevisionList } from "./RevisionList";

export const Courses = () => {
  const queryClient = useQueryClient();
  const [creating, setCreating] = useState(false);
  const [editing, setEditing] = useState<CourseResponse | null>(null);
  const { data: courses, isLoading, error } = useQuery({
    queryKey: ["courses"],
    queryFn: fetchCourses,
  });
  const deleteMutation = useMutation({
    mutationFn: (courseId: string) => deleteCourse(courseId),
    onSuccess: async () => {
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ["courses"] }),
        queryClient.invalidateQueries({ queryKey: ["dashboard"] }),
        queryClient.invalidateQueries({ queryKey: ["notifications"] }),
      ]);
    },
  });

  if (isLoading) {
    return <p>Chargement des cours…</p>;
  }
  if (error) {
    return <p className="text-red-600">{error.message}</p>;
  }

  return (
    <div className="grid gap-4">
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-semibold">Mes cours</h2>
        <button
          className="rounded bg-black px-4 py-2 text-white"
          type="button"
          onClick={() => {
            setEditing(null);
            setCreating((value) => !value);
          }}
        >
          {creating ? "Fermer" : "Nouveau cours"}
        </button>
      </div>
      {creating && (
        <CourseForm
          onSaved={() => setCreating(false)}
          onCancel={() => setCreating(false)}
        />
      )}
      {editing && (
        <CourseForm
          course={editing}
          onSaved={() => setEditing(null)}
          onCancel={() => setEditing(null)}
        />
      )}
      {deleteMutation.error && (
        <p className="text-sm text-red-600">{deleteMutation.error.message}</p>
      )}
      {!courses || courses.length === 0 ? (
        <p className="text-sm text-gray-500">Aucun cours pour le moment.</p>
      ) : (
        <div className="grid gap-4">
          {courses.map((course) => (
            <article key={course.id} className="grid gap-3 rounded border p-4">
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <h3 className="text-lg font-semibold">{course.title}</h3>
                  <p className="text-sm text-gray-600">
                    J0 : {formatDate(course.start_date)} ·{" "}
                    {course.use_global_schedule
                      ? "Séquence globale"
                      : course.schedule_mode === "count"
                        ? `${course.reminder_count ?? 0} rappels`
                        : `Jours : ${(course.exact_days ?? []).map((day) => `J${day}`).join(", ")}`}
                  </p>
                </div>
                <div className="flex gap-2">
                  <button
                    className="rounded border px-3 py-1 text-sm"
                    type="button"
                    onClick={() => {
                      setCreating(false);
                      setEditing(course);
                    }}
                  >
                    Modifier
                  </button>
                  <button
                    className="rounded border px-3 py-1 text-sm text-red-600"
                    type="button"
                    disabled={deleteMutation.isPending}
                    onClick={() => {
                      if (window.confirm(`Supprimer le cours « ${course.title} » ?`)) {
                        deleteMutation.mutate(course.id);
                      }
                    }}
                  >
                    Supprimer
                  </button>
                </div>
              </div>
              <p className="whitespace-pre-wrap text-sm">{course.content}</p>
              <RevisionList
                items={course.revisions}
                emptyMessage="Aucune révision planifiée."
              />
            </article>
          ))}
        </div>
      )}
    </div>
  );
};
