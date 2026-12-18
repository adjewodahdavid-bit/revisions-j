export type ScheduleMode = "exact" | "count";

export type ScheduleValue = {
  mode: ScheduleMode;
  exactDays: string;
  reminderCount: number;
};

type ScheduleFieldsProps = {
  idPrefix: string;
  value: ScheduleValue;
  onChange: (value: ScheduleValue) => void;
};

export const ScheduleFields = ({
  idPrefix,
  value,
  onChange,
}: ScheduleFieldsProps) => {
  const modeId = `${idPrefix}-mode`;
  const daysId = `${idPrefix}-days`;
  const countId = `${idPrefix}-count`;

  return (
    <div className="grid gap-3">
      <label className="grid gap-1 text-sm" htmlFor={modeId}>
        <span>Mode de planification</span>
        <select
          id={modeId}
          className="rounded border px-3 py-2"
          value={value.mode}
          onChange={(event) =>
            onChange({ ...value, mode: event.target.value as ScheduleMode })
          }
        >
          <option value="exact">Jours exacts</option>
          <option value="count">Nombre de rappels</option>
        </select>
      </label>
      {value.mode === "exact" ? (
        <label className="grid gap-1 text-sm" htmlFor={daysId}>
          <span>Jours de révision (séparés par des virgules)</span>
          <input
            id={daysId}
            className="rounded border px-3 py-2"
            value={value.exactDays}
            onChange={(event) =>
              onChange({ ...value, exactDays: event.target.value })
            }
            placeholder="1, 3, 7, 14, 30"
          />
        </label>
      ) : (
        <label className="grid gap-1 text-sm" htmlFor={countId}>
          <span>Nombre de rappels</span>
          <input
            id={countId}
            className="rounded border px-3 py-2"
            type="number"
            min={0}
            max={100}
            value={value.reminderCount}
            onChange={(event) =>
              onChange({
                ...value,
                reminderCount: Number(event.target.value),
              })
            }
          />
        </label>
      )}
    </div>
  );
};
