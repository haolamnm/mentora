import SharedWorkspace from "@/components/workspace/SharedWorkspace";

/**
 * UC-05 postcondition: the session is archived. Same workspace as the live
 * room, but frozen: grey "Archived · read-only" pill + banner, lock icon,
 * disabled toolbar, timestamp, and an "Open synthesis" call to action.
 */
export default function ArchivedSessionPage() {
  return <SharedWorkspace mode="archived" />;
}
