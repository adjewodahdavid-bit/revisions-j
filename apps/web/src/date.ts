export const formatDate = (value: string) =>
  new Date(`${value}T00:00:00Z`).toLocaleDateString("fr-FR", {
    timeZone: "UTC",
  });
