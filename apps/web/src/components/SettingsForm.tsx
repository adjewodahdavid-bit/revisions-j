import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useEffect, useState } from "react";
import type { FormEvent } from "react";

import { fetchSettings, updateSettings } from "@/api/revisions";

import { ScheduleFields } from "./ScheduleFields";
import type { ScheduleValue } from "./ScheduleFields";

const DEFAULT_SCHEDULE: ScheduleValue = {
  mode: "exact",
  exactDays: "1, 3, 7, 14, 30",
  reminderCount: 5,
};

export const SettingsForm = () => {
  const queryClient = useQueryClient();
  const { data, isLoading, error } = useQuery({
    queryKey: ["settings"],
    queryFn: fetchSettings,
  });
  const [schedule, setSchedule] = useState<ScheduleValue>(DEFAULT_SCHEDULE);
  const [saveError, setSaveError] = useState<string | null>(null);

  useEffect(() => {
    if (data) {
      setSchedule({
        mode: data.schedule_mode,
        exactDays: data.exact_days.join(", "),
        reminderCount: data.reminder_count,
      });
    }
  }, [data]);

  const mutation = useMutation({
    mutationFn: updateSettings,
    onSuccess: async () => {
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ["settings"] }),
        queryClient.invalidateQueries({ queryKey: ["courses"] }),
        queryClient.invalidateQueries({ queryKey: ["dashboard"] }),
        queryClient.invalidateQueries({ queryKey: ["notifications"] }),
      ]);
      setSaveError(null);
    },
    onError: (reason) => {
      setSaveError(reason instanceof Error ? reason.message : "La sauvegarde a échoué.");
    },
  });

  const submit = (event: FormEvent) => {
    event.preventDefault();
    const exactDays = schedule.exactDays
      .split(",")
      .map((part) => part.trim())
      .filter(Boolean)
      .map(Number);
    mutation.mutate({
      schedule_mode: schedule.mode,
      exact_days: exactDays,
      reminder_count: schedule.reminderCount,
    });
  };

  if (isLoading) {
    return <p>Chargement des paramètres…</p>;
  }
  if (error) {
    return <p className="text-red-600">{error.message}</p>;
  }

  return (
    <form className="grid max-w-xl gap-4" onSubmit={submit}>
      <h2 className="text-xl font-semibold">Séquence globale par défaut</h2>
      <p className="text-sm text-gray-600">
        Cette séquence s’applique aux cours qui n’ont pas de planification personnalisée.
      </p>
      <ScheduleFields
        idPrefix="global-schedule"
        value={schedule}
        onChange={setSchedule}
      />
      {saveError && <p className="text-sm text-red-600">{saveError}</p>}
      <button
        className="w-fit rounded bg-black px-4 py-2 text-white"
        type="submit"
        disabled={mutation.isPending}
      >
        {mutation.isPending ? "Enregistrement…" : "Enregistrer"}
      </button>
    </form>
  );
};
