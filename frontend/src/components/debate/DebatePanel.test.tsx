import { describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { DebatePanel } from "./DebatePanel";

describe("DebatePanel", () => {
  it("enables the textarea and submit button when status is INITIALIZED", () => {
    render(<DebatePanel status="INITIALIZED" onSubmitArgument={vi.fn()} />);

    expect(screen.getByRole("textbox")).toBeEnabled();
    expect(screen.getByRole("button", { name: /submit/i })).toBeEnabled();
  });

  it("enables the textarea and submit button when status is USER_TURN", () => {
    render(<DebatePanel status="USER_TURN" onSubmitArgument={vi.fn()} />);

    expect(screen.getByRole("textbox")).toBeEnabled();
    expect(screen.getByRole("button", { name: /submit/i })).toBeEnabled();
  });

  it("disables the textarea and submit button when status is AI_TURN", () => {
    render(<DebatePanel status="AI_TURN" onSubmitArgument={vi.fn()} />);

    expect(screen.getByRole("textbox")).toBeDisabled();
    expect(screen.getByRole("button", { name: /submit/i })).toBeDisabled();
  });

  it("renders the AI-turn skeleton when status is AI_TURN", () => {
    render(<DebatePanel status="AI_TURN" onSubmitArgument={vi.fn()} />);

    expect(screen.getByTestId("ai-turn-skeleton")).toBeInTheDocument();
  });

  it.each(["INITIALIZED", "USER_TURN"] as const)(
    "does not render the AI-turn skeleton when status is %s",
    (status) => {
      render(<DebatePanel status={status} onSubmitArgument={vi.fn()} />);

      expect(screen.queryByTestId("ai-turn-skeleton")).not.toBeInTheDocument();
    }
  );

  it("calls onSubmitArgument with the textarea value when the form is submitted", async () => {
    const user = userEvent.setup();
    const onSubmitArgument = vi.fn();
    render(<DebatePanel status="USER_TURN" onSubmitArgument={onSubmitArgument} />);

    await user.type(screen.getByRole("textbox"), "My argument text");
    await user.click(screen.getByRole("button", { name: /submit/i }));

    expect(onSubmitArgument).toHaveBeenCalledWith("My argument text");
  });

  it("disables the textarea and submit button while isSubmitting is true even when status is USER_TURN", () => {
    render(<DebatePanel status="USER_TURN" onSubmitArgument={vi.fn()} isSubmitting />);

    expect(screen.getByRole("textbox")).toBeDisabled();
    expect(screen.getByRole("button", { name: /submit/i })).toBeDisabled();
  });

  it("renders the error message when error is provided", () => {
    render(
      <DebatePanel
        status="USER_TURN"
        onSubmitArgument={vi.fn()}
        error="It is not your turn. Wait for the AI's response."
      />
    );

    expect(screen.getByRole("alert")).toHaveTextContent(
      "It is not your turn. Wait for the AI's response."
    );
  });

  it("does not render an error message when error is absent", () => {
    render(<DebatePanel status="USER_TURN" onSubmitArgument={vi.fn()} />);

    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  });

  it("keeps the text after submitting so a rejected argument is not lost", async () => {
    const user = userEvent.setup();
    render(<DebatePanel status="USER_TURN" onSubmitArgument={vi.fn()} />);

    await user.type(screen.getByRole("textbox"), "Too short");
    await user.click(screen.getByRole("button", { name: /submit/i }));

    expect(screen.getByRole("textbox")).toHaveValue("Too short");
  });

  it("sends the text as the final argument when the debate is ended", async () => {
    const user = userEvent.setup();
    const onSubmitArgument = vi.fn();
    const onSubmitFinalArgument = vi.fn();
    render(
      <DebatePanel
        status="USER_TURN"
        onSubmitArgument={onSubmitArgument}
        onSubmitFinalArgument={onSubmitFinalArgument}
      />
    );

    await user.type(screen.getByRole("textbox"), "My closing argument");
    await user.click(screen.getByRole("button", { name: /end debate/i }));

    expect(onSubmitFinalArgument).toHaveBeenCalledWith("My closing argument");
    expect(onSubmitArgument).not.toHaveBeenCalled();
  });

  it.each(["INITIALIZED", "AI_TURN"] as const)(
    "does not offer to end the debate when status is %s",
    (status) => {
      render(
        <DebatePanel
          status={status}
          onSubmitArgument={vi.fn()}
          onSubmitFinalArgument={vi.fn()}
        />
      );

      expect(screen.queryByRole("button", { name: /end debate/i })).not.toBeInTheDocument();
    }
  );
});
