import { createFileRoute } from "@tanstack/react-router";

import { useAppName } from "@/app-name";
import { Courses } from "@/components/Courses";
import { Dashboard } from "@/components/Dashboard";
import { NotificationBell } from "@/components/NotificationBell";
import { SettingsForm } from "@/components/SettingsForm";

const Home = () => {
  const appName = useAppName();

  return (
    <div className="min-h-full bg-gray-50">
      <header className="border-b bg-white">
        <div className="mx-auto flex max-w-5xl items-center justify-between p-4">
          <h1 className="text-2xl font-bold">{appName}</h1>
          <NotificationBell />
        </div>
        <nav className="mx-auto flex max-w-5xl gap-4 px-4 pb-3 text-sm">
          <a href="#dashboard">Tableau de bord</a>
          <a href="#courses">Cours</a>
          <a href="#settings">Paramètres</a>
        </nav>
      </header>
      <main className="mx-auto grid max-w-5xl gap-8 p-4">
        <section id="dashboard">
          <Dashboard />
        </section>
        <section id="courses">
          <Courses />
        </section>
        <section id="settings">
          <SettingsForm />
        </section>
      </main>
    </div>
  );
};

export const Route = createFileRoute("/")({
  component: Home,
});
