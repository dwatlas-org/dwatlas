import { redirect } from "react-router";
import { logout } from "@/lib/api";

export async function logoutLoader() {
  const response = await logout();
  if (response.ok) {
    throw redirect("/");
  } else {
    throw new Error("Logout failed.");
  }
}
