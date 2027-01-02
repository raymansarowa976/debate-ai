import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import { Scorecard } from "./Scorecard";
import type { ScorecardDTO } from "@/lib/api/matches";

const scorecard: ScorecardDTO = {
  winner: "USER",
  user: { logic: 80, evidence: 70, rhetoric: 65, adherence: 90, average: 76.25 },
  ai: { logic: 60, evidence: 55, rhetoric: 75, adherence: 85, average: 68.75 },
  fallacies: [{ side: "AI", type: "strawman", explanation: "Misrepresented the claim." }],
};

describe("Scorecard", () => {
  it.each([
    ["USER", "You won this debate"],
    ["AI", "The AI won this debate"],
    ["DRAW", "This debate is a draw"],
  ] as const)("announces the result when the winner is %s", (winner, headline) => {
    render(<Scorecard scorecard={{ ...scorecard, winner }} />);

    expect(screen.getByRole("heading", { name: headline })).toBeInTheDocument();
  });

  it.each([
    ["Logic 80 60"],
    ["Evidence 70 55"],
    ["Rhetoric 65 75"],
    ["Adherence 90 85"],
    ["Average 76.3 68.8"],
  ])("shows both sides' scores in the row %s", (name) => {
    render(<Scorecard scorecard={scorecard} />);

    expect(screen.getByRole("row", { name })).toBeInTheDocument();
  });

  it("shows each fallacy with its explanation", () => {
    render(<Scorecard scorecard={scorecard} />);

    const item = screen.getByRole("listitem");
    expect(item).toHaveTextContent("AI");
    expect(item).toHaveTextContent("strawman");
    expect(item).toHaveTextContent("Misrepresented the claim.");
  });

  it("says so when there are no fallacies", () => {
    render(<Scorecard scorecard={{ ...scorecard, fallacies: [] }} />);

    expect(screen.getByText(/didn't flag any/i)).toBeInTheDocument();
  });

  it("shows a single score column and no winner for an older scorecard", () => {
    render(
      <Scorecard
        scorecard={{
          winner: null,
          user: scorecard.user,
          ai: null,
          fallacies: [{ type: "strawman", explanation: "Misrepresented the claim." }],
        }}
      />
    );

    expect(screen.getByRole("heading", { name: "Debate scorecard" })).toBeInTheDocument();
    expect(screen.getByText(/judged as a whole/i)).toBeInTheDocument();
    expect(screen.getByRole("columnheader", { name: "Score" })).toBeInTheDocument();
    expect(screen.queryByRole("columnheader", { name: "AI" })).not.toBeInTheDocument();
  });
});
