import { useMutation, useQueryClient } from "@tanstack/react-query";

import { completeRevision } from "@/api/revisions";
import type { DashboardRevision, RevisionResponse } from "@/api/generated/types.gen";
import { formatDate } from "@/date";

type RevisionItem = DashboardRevision | RevisionResponse;

type RevisionListProps = {
  items: RevisionItem[];
  emptyMessage: string;
  showCourse?: boolean;
};

export const RevisionList = ({
  items,
  emptyMessage,
  showCourse = false,
}: RevisionListProps) => {
  const queryClient = useQueryClient();
  const mutation = useMutation({
    mutationFn: ({ courseId, revisionId }: { courseId: string; revisionId: string }) =>
      completeRevision(courseId, revisionId),
    onSuccess: async () => {
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ["dashboard"] }),
        queryClient.invalidateQueries({ queryKey: ["courses"] }),
        queryClient.invalidateQueries({ queryKey: ["notifications"] }),
      ]);
    },
  });

  if (items.length === 0) {
    return <p className="text-sm text-gray-500">{emptyMessage}</p>;
  }

  return (
    <ul className="grid gap-2">
      {items.map((item) => {
        const courseTitle = "course_title" in item ? item.course_title : undefined;
        return (
          <li
            key={item.id}
            className="flex flex-wrap items-center justify-between gap-2 rounded border p-3"
          >
            <div>
              {showCourse && courseTitle && (
                <p className="font-medium">{courseTitle}</p>
              )}
              <p className="text-sm">
                {item.label} · {formatDate(item.due_date)}
              </p>
              {item.completed_on && (
                <p className="text-sm text-green-700">
                  Terminée le {formatDate(item.completed_on)}
                </p>
              )}
            </div>
            {!item.completed_on && (
              <button
                className="rounded border px-3 py-1 text-sm"
                type="button"
                disabled={mutation.isPending}
                onClick={() =>
                  mutation.mutate({ courseId: item.course_id, revisionId: item.id })
                }
              >
                Terminer
              </button>
            )}
          </li>
        );
      })}
    </ul>
  );
};
