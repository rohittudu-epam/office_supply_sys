"use client";

import AuthGuard from "@/components/AuthGuard";

export default function RequestsLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return <AuthGuard>{children}</AuthGuard>;
}
