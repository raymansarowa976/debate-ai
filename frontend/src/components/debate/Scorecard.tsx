import { cn } from "@/lib/utils";
import type { ScorecardDTO, SideScores } from "@/lib/api/matches";

export interface ScorecardProps {
  scorecard: ScorecardDTO;
}

const CRITERIA: { key: keyof SideScores; label: string }[] = [
  { key: "logic", label: "Logic" },
  { key: "evidence", label: "Evidence" },
  { key: "rhetoric", label: "Rhetoric" },
  { key: "adherence", label: "Adherence" },
  { key: "average", label: "Average" },
];

const HEADLINES = {
  USER: "You won this debate",
  AI: "The AI won this debate",
  DRAW: "This debate is a draw",
};

function formatScore(score: number): string {
  return String(Math.round(score * 10) / 10);
}

function ScoreCell({ score, leads }: { score: number; leads: boolean }) {
  return (
    <td
      className={cn(
        "py-2 text-right tabular-nums",
        leads ? "font-semibold text-foreground" : "text-muted-foreground"
      )}
    >
      {formatScore(score)}
    </td>
  );
}

function ScoreTable({ user, ai }: { user: SideScores; ai: SideScores | null }) {
  return (
    <table className="w-full text-sm">
      <thead>
        <tr className="border-b border-border text-xs text-muted-foreground">
          <th scope="col" className="py-2 text-left font-medium">
            Criterion
          </th>
          <th scope="col" className="w-20 py-2 text-right font-medium">
            {ai ? "You" : "Score"}
          </th>
          {ai && (
            <th scope="col" className="w-20 py-2 text-right font-medium">
              AI
            </th>
          )}
        </tr>
      </thead>
      <tbody>
        {CRITERIA.map(({ key, label }) => (
          <tr key={key} className="border-b border-border last:border-b-0">
            <th scope="row" className="py-2 text-left font-medium">
              {label}
            </th>
            <ScoreCell score={user[key]} leads={!ai || user[key] >= ai[key]} />
            {ai && <ScoreCell score={ai[key]} leads={ai[key] >= user[key]} />}
          </tr>
        ))}
      </tbody>
    </table>
  );
}

export function Scorecard({ scorecard }: ScorecardProps) {
  const { winner, user, ai, fallacies } = scorecard;

  return (
    <section aria-labelledby="scorecard-heading" className="space-y-6">
      <div>
        <h2 id="scorecard-heading" className="text-xl font-semibold tracking-tight">
          {winner ? HEADLINES[winner] : "Debate scorecard"}
        </h2>
        {!ai && (
          <p className="mt-1 text-sm text-muted-foreground">
            This debate was judged as a whole, before each side was scored separately, so it has
            no winner.
          </p>
        )}
      </div>

      {user && <ScoreTable user={user} ai={ai} />}

      <div className="space-y-3">
        <h3 className="text-sm font-medium">Logical fallacies</h3>
        {fallacies.length === 0 ? (
          <p className="text-sm text-muted-foreground">The judge didn&apos;t flag any.</p>
        ) : (
          <ul className="space-y-3">
            {fallacies.map((fallacy, index) => (
              <li key={index} className="rounded-lg border border-border p-3">
                {fallacy.side && (
                  <p className="text-xs font-medium text-muted-foreground">
                    {fallacy.side === "AI" ? "AI" : "You"}
                  </p>
                )}
                <p className="text-sm font-medium first-letter:uppercase">{fallacy.type}</p>
                <p className="mt-0.5 text-sm text-muted-foreground">{fallacy.explanation}</p>
              </li>
            ))}
          </ul>
        )}
      </div>
    </section>
  );
}
