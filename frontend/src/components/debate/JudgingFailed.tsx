import { Button } from "@/components/ui/button";

export interface JudgingFailedProps {
  onRetry: () => void;
  isRetrying?: boolean;
  error?: string | null;
}

export function JudgingFailed({ onRetry, isRetrying = false, error = null }: JudgingFailedProps) {
  return (
    <div className="space-y-3">
      <div
        role="alert"
        className="rounded-lg border border-destructive/30 bg-destructive/10 p-3 text-sm text-destructive"
      >
        {error ??
          "Something went wrong while judging this debate. Your arguments are saved, so you can try again."}
      </div>
      <Button
        type="button"
        size="lg"
        className="w-full"
        disabled={isRetrying}
        onClick={onRetry}
      >
        {isRetrying ? "Trying Again…" : "Try Again"}
      </Button>
    </div>
  );
}
