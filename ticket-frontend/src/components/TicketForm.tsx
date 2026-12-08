import { type FormEvent, useState } from "react";
import { createTicket } from "../services/ticketApi";
import type {
  Ticket,
  TicketPriority,
  TicketStatus,
} from "../types/ticket";
import { ErrorMessage } from "./ErrorMessage";

interface TicketFormProps {
  onCreated: (ticket: Ticket) => void;
  onCancel: () => void;
}

interface FormErrors {
  title?: string;
}

export function TicketForm({ onCreated, onCancel }: TicketFormProps) {
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [status, setStatus] = useState<TicketStatus>("open");
  const [priority, setPriority] = useState<TicketPriority>("medium");
  const [fieldErrors, setFieldErrors] = useState<FormErrors>({});
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const validate = (): FormErrors => {
    const errors: FormErrors = {};
    const trimmedTitle = title.trim();
    if (!trimmedTitle) {
      errors.title = "Title is required.";
    } else if (trimmedTitle.length < 3) {
      errors.title = "Title must be at least 3 characters.";
    } else if (trimmedTitle.length > 200) {
      errors.title = "Title must be 200 characters or fewer.";
    }

    return errors;
  };

  const handleSubmit = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setSubmitError(null);
    setSuccessMessage(null);

    const errors = validate();
    setFieldErrors(errors);
    if (Object.keys(errors).length > 0) {
      return;
    }

    setIsSubmitting(true);
    try {
      const created = await createTicket({
        title: title.trim(),
        description: description.trim() ? description.trim() : null,
        status,
        priority,
      });
      setSuccessMessage(`Ticket #${created.id} created successfully.`);
      setTitle("");
      setDescription("");
      setStatus("open");
      setPriority("medium");
      onCreated(created);
    } catch (err) {
      setSubmitError(
        err instanceof Error ? err.message : "Failed to create ticket."
      );
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <section className="form-card" aria-labelledby="create-ticket-heading">
      <div className="section-header">
        <div>
          <h2 id="create-ticket-heading">Create New Ticket</h2>
          <p className="section-subtitle">
            Submit a new support ticket to the Ticket Management API.
          </p>
        </div>
        <button type="button" className="btn btn-secondary" onClick={onCancel}>
          Back to Tickets
        </button>
      </div>

      {submitError && <ErrorMessage message={submitError} />}
      {successMessage && (
        <div className="success-banner" role="status" aria-live="polite">
          {successMessage}
        </div>
      )}

      <form onSubmit={(e) => void handleSubmit(e)} noValidate className="ticket-form">
        <div className="form-field">
          <label htmlFor="ticket-title">
            Title <span className="required-mark" aria-hidden="true">*</span>
          </label>
          <input
            id="ticket-title"
            name="title"
            type="text"
            value={title}
            onChange={(e) => {
              setTitle(e.target.value);
              if (fieldErrors.title) {
                setFieldErrors((prev) => ({ ...prev, title: undefined }));
              }
            }}
            placeholder="e.g., Login page timeout on slow networks"
            aria-required="true"
            aria-invalid={Boolean(fieldErrors.title)}
            aria-describedby={fieldErrors.title ? "title-error" : undefined}
          />
          {fieldErrors.title && (
            <p id="title-error" className="field-error" role="alert">
              {fieldErrors.title}
            </p>
          )}
        </div>

        <div className="form-field">
          <label htmlFor="ticket-description">Description</label>
          <textarea
            id="ticket-description"
            name="description"
            rows={4}
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Describe the issue, steps to reproduce, or expected behavior..."
          />
        </div>

        <div className="form-row">
          <div className="form-field">
            <label htmlFor="ticket-status">Status</label>
            <select
              id="ticket-status"
              name="status"
              value={status}
              onChange={(e) => setStatus(e.target.value as TicketStatus)}
            >
              <option value="open">Open</option>
              <option value="in_progress">In Progress</option>
              <option value="closed">Closed</option>
            </select>
          </div>

          <div className="form-field">
            <label htmlFor="ticket-priority">Priority</label>
            <select
              id="ticket-priority"
              name="priority"
              value={priority}
              onChange={(e) => setPriority(e.target.value as TicketPriority)}
            >
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
              <option value="urgent">Urgent</option>
            </select>
          </div>

        </div>

        <div className="form-actions">
          <button
            type="button"
            className="btn btn-secondary"
            onClick={onCancel}
            disabled={isSubmitting}
          >
            Cancel
          </button>
          <button
            type="submit"
            className="btn btn-primary"
            disabled={isSubmitting}
          >
            {isSubmitting ? "Creating..." : "Create Ticket"}
          </button>
        </div>
      </form>
    </section>
  );
}
