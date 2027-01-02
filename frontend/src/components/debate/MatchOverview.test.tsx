import { describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MatchOverview } from "./MatchOverview";

const loggedInUser = { id: 1, username: "debater", email: "debater@example.com" };

describe("MatchOverview", () => {
  it("renders a logo link back to home", () => {
    render(
      <MatchOverview
        user={loggedInUser}
        topic="Should AI write laws?"
        status="USER_TURN"
        gradingEvents={[]}
        onSubmitArgument={vi.fn()}
      />
    );

    expect(screen.getByRole("link", { name: /debateai/i })).toHaveAttribute("href", "/");
  });

  it("renders the topic as the page heading", () => {
    render(
      <MatchOverview
        user={loggedInUser}
        topic="Should AI write laws?"
        status="USER_TURN"
        gradingEvents={[]}
        onSubmitArgument={vi.fn()}
      />
    );

    expect(
      screen.getByRole("heading", { name: "Should AI write laws?", level: 1 })
    ).toBeInTheDocument();
  });

  it.each([
    ["INITIALIZED", /make your strongest opening argument/i],
    ["USER_TURN", /make your strongest argument/i],
    ["AI_TURN", /waiting for the ai to respond/i],
    ["EVALUATING", /judge is scoring/i],
    ["EVALUATION_FAILED", /couldn't score/i],
    ["COMPLETED", /debate has concluded/i],
  ] as const)("renders a status subtitle for %s", (status, expected) => {
    render(
      <MatchOverview
        user={loggedInUser}
        topic="Should AI write laws?"
        status={status}
        gradingEvents={[]}
        onSubmitArgument={vi.fn()}
      />
    );

    expect(screen.getByText(expected)).toBeInTheDocument();
  });

  it("shows grading progress when the match is evaluating", () => {
    render(
      <MatchOverview
        user={loggedInUser}
        topic="Should AI write laws?"
        status="EVALUATING"
        gradingEvents={["JUDGE_START"]}
        onSubmitArgument={vi.fn()}
      />
    );

    expect(screen.getByTestId("grading-progress")).toBeInTheDocument();
  });

  it("does not show grading progress outside of the evaluating status", () => {
    render(
      <MatchOverview
        user={loggedInUser}
        topic="Should AI write laws?"
        status="USER_TURN"
        gradingEvents={[]}
        onSubmitArgument={vi.fn()}
      />
    );

    expect(screen.queryByTestId("grading-progress")).not.toBeInTheDocument();
  });

  it("forwards argument submission to onSubmitArgument", async () => {
    const user = userEvent.setup();
    const onSubmitArgument = vi.fn();
    render(
      <MatchOverview
        user={loggedInUser}
        topic="Should AI write laws?"
        status="USER_TURN"
        gradingEvents={[]}
        onSubmitArgument={onSubmitArgument}
      />
    );

    await user.type(screen.getByRole("textbox"), "My argument text");
    await user.click(screen.getByRole("button", { name: /submit/i }));

    expect(onSubmitArgument).toHaveBeenCalledWith("My argument text");
  });

  it("renders the error message when error is provided", () => {
    render(
      <MatchOverview
        user={loggedInUser}
        topic="Should AI write laws?"
        status="USER_TURN"
        gradingEvents={[]}
        onSubmitArgument={vi.fn()}
        error="Topic must not be empty."
      />
    );

    expect(screen.getByRole("alert")).toHaveTextContent("Topic must not be empty.");
  });

  it("renders the transcript when rounds are provided", () => {
    render(
      <MatchOverview
        user={loggedInUser}
        topic="Should AI write laws?"
        status="USER_TURN"
        rounds={[
          {
            id: 1,
            round_number: 1,
            messages: [
              { id: 1, sender: "USER", content: "My opening argument", created_at: "now" },
            ],
          },
        ]}
        gradingEvents={[]}
        onSubmitArgument={vi.fn()}
      />
    );

    expect(screen.getByText("My opening argument")).toBeInTheDocument();
  });

  it("shows the AI thinking indicator in the transcript while status is AI_TURN", () => {
    render(
      <MatchOverview
        user={loggedInUser}
        topic="Should AI write laws?"
        status="AI_TURN"
        rounds={[
          {
            id: 1,
            round_number: 1,
            messages: [
              { id: 1, sender: "USER", content: "My opening argument", created_at: "now" },
            ],
          },
        ]}
        gradingEvents={[]}
        onSubmitArgument={vi.fn()}
      />
    );

    expect(screen.getByTestId("ai-thinking-indicator")).toBeInTheDocument();
  });

  it("renders Sign Up and Sign In links when signed out", () => {
    render(
      <MatchOverview
        user={null}
        topic="Should AI write laws?"
        status="USER_TURN"
        gradingEvents={[]}
        onSubmitArgument={vi.fn()}
      />
    );

    expect(screen.getByRole("link", { name: /sign up/i })).toHaveAttribute("href", "/register");
    expect(screen.getByRole("link", { name: /sign in/i })).toHaveAttribute("href", "/login");
  });

  it("calls onLogout when the Log Out button is clicked", async () => {
    const user = userEvent.setup();
    const onLogout = vi.fn();
    render(
      <MatchOverview
        user={loggedInUser}
        topic="Should AI write laws?"
        status="USER_TURN"
        gradingEvents={[]}
        onSubmitArgument={vi.fn()}
        onLogout={onLogout}
      />
    );

    await user.click(screen.getByRole("button", { name: /log out/i }));

    expect(onLogout).toHaveBeenCalledOnce();
  });

  it("shows the verdict and scorecard once the match is completed", () => {
    render(
      <MatchOverview
        user={loggedInUser}
        topic="Should AI write laws?"
        status="COMPLETED"
        scorecard={{
          winner: "AI",
          user: { logic: 50, evidence: 50, rhetoric: 50, adherence: 50, average: 50 },
          ai: { logic: 70, evidence: 70, rhetoric: 70, adherence: 70, average: 70 },
          fallacies: [],
        }}
        gradingEvents={[]}
        onSubmitArgument={vi.fn()}
      />
    );

    expect(screen.getByText("[Final Verdict]")).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "The AI won this debate" })).toBeInTheDocument();
  });

  it.each(["EVALUATING", "EVALUATION_FAILED", "COMPLETED"] as const)(
    "hides the argument box when status is %s",
    (status) => {
      render(
        <MatchOverview
          user={loggedInUser}
          topic="Should AI write laws?"
          status={status}
          gradingEvents={[]}
          onSubmitArgument={vi.fn()}
        />
      );

      expect(screen.queryByRole("textbox")).not.toBeInTheDocument();
    }
  );

  it("empties the argument box once a new round is added", async () => {
    const user = userEvent.setup();
    const props = {
      user: loggedInUser,
      topic: "Should AI write laws?",
      gradingEvents: [],
      onSubmitArgument: vi.fn(),
    };
    const { rerender } = render(<MatchOverview {...props} status="USER_TURN" rounds={[]} />);
    await user.type(screen.getByRole("textbox"), "My argument");

    rerender(
      <MatchOverview
        {...props}
        status="AI_TURN"
        rounds={[{ id: 1, round_number: 1, messages: [] }]}
      />
    );

    expect(screen.getByRole("textbox")).toHaveValue("");
  });

  it("offers to try again when judging failed", async () => {
    const user = userEvent.setup();
    const onRetryJudging = vi.fn();
    render(
      <MatchOverview
        user={loggedInUser}
        topic="Should AI write laws?"
        status="EVALUATION_FAILED"
        gradingEvents={[]}
        onSubmitArgument={vi.fn()}
        onRetryJudging={onRetryJudging}
      />
    );

    expect(screen.getByRole("alert")).toHaveTextContent(/your arguments are saved/i);
    await user.click(screen.getByRole("button", { name: "Try Again" }));

    expect(onRetryJudging).toHaveBeenCalledOnce();
  });
});
