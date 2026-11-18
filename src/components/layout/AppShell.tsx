import { useEffect, useState, type ReactNode } from "react";
import { AppSidebar } from "./AppSidebar";
import { ConnectionBadge } from "@/components/soc/ConnectionBadge";

export function AppShell({ children }: { children: ReactNode }) {
  const [collapsed, setCollapsed] = useState(false);

  useEffect(() => {
    const stored = window.localStorage.getItem("sentinel.sidebarCollapsed");
    if (stored) setCollapsed(stored === "true");
  }, []);

  const toggle = () => {
    setCollapsed((c) => {
      window.localStorage.setItem("sentinel.sidebarCollapsed", String(!c));
      return !c;
    });
  };

  return (
    <div className="flex min-h-screen w-full overflow-x-hidden">
      <div className="hidden md:block">
        <AppSidebar collapsed={collapsed} onToggle={toggle} />
      </div>
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="glass sticky top-0 z-20 flex items-center justify-between gap-4 px-4 py-3 md:px-8">
          <p className="label-eyebrow">Sentinel AI · Blue Team Operations</p>
          <ConnectionBadge />
        </header>
        <main className="min-w-0 flex-1 px-4 py-6 md:px-8 md:py-8">{children}</main>
      </div>
    </div>
  );
}
