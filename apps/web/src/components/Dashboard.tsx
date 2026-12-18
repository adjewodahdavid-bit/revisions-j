import { useQuery } from "@tanstack/react-query";
import type { ReactNode } from "react";

import { fetchDashboard } from "@/api/revisions";

import { RevisionList } from "./RevisionList";

const Section = ({
  title,
  count,
  children,
}: {
  title: string;
  count: number;
  children: ReactNode;
}) => (
  <section className="grid gap-2">
    <h2 className="text-lg font-semibold">
      {title} ({count})
    </h2>
    {children}
  </section>
);

export const Dashboard = () => {
  const { data, isLoading, error } = useQuery({
    queryKey: ["dashboard"],
    queryFn: fetchDashboard,
  });

  if (isLoading) {
    return <p>Chargement du tableau de bord…</p>;
  }
  if (error) {
    return <p className="text-red-600">{error.message}</p>;
  }
  if (!data) {
    return null;
  }

  return (
    <div className="grid gap-6">
      <Section title="Révisions du jour" count={data.due.length}>
        <RevisionList
          items={data.due}
          emptyMessage="Aucune révision prévue aujourd’hui."
          showCourse
        />
      </Section>
      <Section title="En retard" count={data.overdue.length}>
        <RevisionList
          items={data.overdue}
          emptyMessage="Aucune révision en retard."
          showCourse
        />
      </Section>
      <Section title="À venir" count={data.upcoming.length}>
        <RevisionList
          items={data.upcoming}
          emptyMessage="Aucune révision à venir."
          showCourse
        />
      </Section>
      <Section title="Terminées" count={data.completed.length}>
        <RevisionList
          items={data.completed}
          emptyMessage="Aucune révision terminée."
          showCourse
        />
      </Section>
    </div>
  );
};
