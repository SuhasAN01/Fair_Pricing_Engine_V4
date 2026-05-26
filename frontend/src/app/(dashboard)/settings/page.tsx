"use client";

import { useState } from "react";
import { toast } from "sonner";
import { Header } from "@/components/layout/header";
import { Button } from "@/components/ui/button";
import { Card, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useAuth } from "@/context/auth-context";
import { useTheme } from "@/context/theme-context";
import { api } from "@/lib/api";

export default function SettingsPage() {
  const { user, refresh } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const [fullName, setFullName] = useState(user?.full_name ?? "");
  const [saving, setSaving] = useState(false);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      await api("/users/me", {
        method: "PATCH",
        body: JSON.stringify({ full_name: fullName }),
      });
      await refresh();
      toast.success("Profile updated successfully");
    } catch (err) {
      toast.error(err instanceof Error ? err.message : "Update failed");
    } finally {
      setSaving(false);
    }
  };

  return (
    <>
      <Header title="Settings" subtitle="Manage your account and preferences" />
      <main className="p-8 max-w-2xl space-y-6">
        {/* Profile Settings */}
        <Card>
          <CardTitle>Profile</CardTitle>
          <form onSubmit={handleSave} className="mt-4 space-y-4">
            <div>
              <Label htmlFor="full-name">Full Name</Label>
              <Input
                id="full-name"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                minLength={2}
                maxLength={255}
                required
              />
            </div>
            <div>
              <Label>Email</Label>
              <Input value={user?.email ?? ""} disabled className="opacity-60 cursor-not-allowed" />
              <p className="mt-1 text-xs text-slate-500">Email cannot be changed.</p>
            </div>
            <div>
              <Label>Role</Label>
              <Input value={user?.role ?? ""} disabled className="opacity-60 cursor-not-allowed capitalize" />
            </div>
            <Button type="submit" disabled={saving}>
              {saving ? "Saving..." : "Save Changes"}
            </Button>
          </form>
        </Card>

        {/* Appearance */}
        <Card>
          <CardTitle>Appearance</CardTitle>
          <div className="mt-4 flex items-center justify-between">
            <div>
              <p className="text-sm font-medium">Theme</p>
              <p className="text-sm text-slate-500">Currently: {theme === "dark" ? "Dark Mode" : "Light Mode"}</p>
            </div>
            <Button variant="outline" onClick={toggleTheme}>
              Switch to {theme === "dark" ? "Light" : "Dark"}
            </Button>
          </div>
        </Card>

        {/* API Info */}
        <Card>
          <CardTitle>API Configuration</CardTitle>
          <div className="mt-4">
            <Label>API Endpoint</Label>
            <Input
              value={process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1"}
              disabled
              className="opacity-60 cursor-not-allowed font-mono text-xs"
            />
          </div>
        </Card>
      </main>
    </>
  );
}
