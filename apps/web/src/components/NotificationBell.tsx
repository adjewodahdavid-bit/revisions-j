import { useQuery } from "@tanstack/react-query";
import { useState } from "react";

import { fetchTodayNotifications } from "@/api/revisions";
import { formatDate } from "@/date";

export const NotificationBell = () => {
  const [open, setOpen] = useState(false);
  const { data } = useQuery({
    queryKey: ["notifications"],
    queryFn: fetchTodayNotifications,
  });
  const count = data?.count ?? 0;

  return (
    <div className="relative">
      <button
        className="relative rounded border px-3 py-2"
        type="button"
        aria-label={`Révisions du jour : ${count}`}
        aria-expanded={open}
        onClick={() => setOpen((value) => !value)}
      >
        <span aria-hidden="true">🔔</span>
        {count > 0 && (
          <span className="absolute -right-2 -top-2 rounded-full bg-red-600 px-2 py-0.5 text-xs text-white">
            {count}
          </span>
        )}
      </button>
      {open && (
        <div className="absolute right-0 z-10 mt-2 w-72 rounded border bg-white p-3 shadow">
          <h2 className="font-semibold">Révisions du jour</h2>
          {count === 0 ? (
            <p className="mt-2 text-sm text-gray-500">Aucune révision aujourd’hui.</p>
          ) : (
            <ul className="mt-2 grid gap-2">
              {data?.revisions.map((revision) => (
                <li key={revision.id} className="text-sm">
                  <p className="font-medium">{revision.course_title}</p>
                  <p>
                    {revision.label} · {formatDate(revision.due_date)}
                  </p>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
    </div>
  );
};
