import type { Metadata } from "next";
import Link from "next/link";
import { Button } from "@/components/ui/button";
import { publicConfig } from "@/env.public";

export const metadata: Metadata = {
  title: "AI ACTION",
  description: "Wellbeing and belonging support for students and staff.",
  robots: { index: true, follow: true },
};

export default function LandingPage() {
  return (
    <main id="main" tabIndex={-1} className="mx-auto flex w-full max-w-2xl flex-1 flex-col justify-center gap-6 p-8">
      <h1 className="text-3xl font-semibold tracking-tight">
        {publicConfig.NEXT_PUBLIC_APP_NAME}: AI ACTION
      </h1>
      <p className="text-muted-foreground">
        SMART Wellbeing &amp; Belonging. One place for student support and the staff who provide it.
      </p>
      <div>
        <Button asChild>
          <Link href="/login">Sign in</Link>
        </Button>
      </div>
    </main>
  );
}
