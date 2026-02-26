import type { ReactNode } from "react";

interface AuthLayoutProps {
  title: string;
  children: ReactNode;
}

/**
 * Common layout for all auth pages
 * Provides consistent card design with gradient background
 */
export function AuthLayout({ title, children }: AuthLayoutProps) {
  return (
    <main className="min-h-screen flex items-center justify-center bg-gradient-to-br from-[hsl(var(--background))] to-[hsl(var(--muted))] p-4">
      <article className="w-full max-w-md bg-card rounded-lg shadow-lg p-8">
        <h1 className="text-3xl font-bold text-center mb-8 text-foreground">
          {title}
        </h1>
        {children}
      </article>
    </main>
  );
}
