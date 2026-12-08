import { type FormEvent, useCallback, useEffect, useState } from "react";
import { createComment, getTicketComments } from "../services/ticketApi";
import type { Comment, User } from "../types/ticket";
import { ErrorMessage } from "./ErrorMessage";
import { Loading } from "./Loading";

interface CommentSectionProps {
  ticketId: number;
  users: User[];
}

export function CommentSection({ ticketId, users }: CommentSectionProps) {
  const [comments, setComments] = useState<Comment[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);

  const [content, setContent] = useState("");
  const [validationError, setValidationError] = useState<string | null>(null);
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const userMap = new Map(users.map((user) => [user.id, user]));

  const loadComments = useCallback(async () => {
    setIsLoading(true);
    setLoadError(null);
    try {
      const data = await getTicketComments(ticketId);
      setComments(data);
    } catch (err) {
      setLoadError(
        err instanceof Error ? err.message : "Failed to load comments."
      );
    } finally {
      setIsLoading(false);
    }
  }, [ticketId]);

  useEffect(() => {
    void loadComments();
  }, [loadComments]);

  const handleSubmit = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setValidationError(null);
    setSubmitError(null);

    if (!content.trim()) {
      setValidationError("Comment content cannot be empty.");
      return;
    }

    setIsSubmitting(true);
    try {
      await createComment(ticketId, {
        content: content.trim(),
      });
      setContent("");
      await loadComments();
    } catch (err) {
      setSubmitError(
        err instanceof Error ? err.message : "Failed to post comment."
      );
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <section className="comments-section" aria-labelledby="comments-heading">
      <h3 id="comments-heading">Comments ({comments.length})</h3>

      {isLoading && <Loading message="Loading comments..." />}

      {!isLoading && loadError && (
        <ErrorMessage message={loadError} onRetry={() => void loadComments()} />
      )}

      {!isLoading && !loadError && comments.length === 0 && (
        <p className="empty-comments">No comments on this ticket yet.</p>
      )}

      {!isLoading && !loadError && comments.length > 0 && (
        <ul className="comment-list">
          {comments.map((comment) => {
            const author = userMap.get(comment.user_id);
            const timestamp = new Date(comment.created_at).toLocaleString();
            return (
              <li key={comment.id} className="comment-item">
                <div className="comment-header">
                  <strong>
                    {author ? author.name : `User #${comment.user_id}`}
                  </strong>
                  <time dateTime={comment.created_at}>{timestamp}</time>
                </div>
                <p className="comment-content">{comment.content}</p>
              </li>
            );
          })}
        </ul>
      )}

      <form onSubmit={(e) => void handleSubmit(e)} noValidate className="comment-form">
        <h4>Add a Comment</h4>

        {submitError && <ErrorMessage message={submitError} />}

        <div className="form-field">
          <label htmlFor="comment-content">Comment</label>
          <textarea
            id="comment-content"
            rows={3}
            value={content}
            onChange={(e) => {
              setContent(e.target.value);
              if (validationError) {
                setValidationError(null);
              }
            }}
            placeholder="Write a comment..."
            aria-invalid={Boolean(validationError)}
            aria-describedby={validationError ? "comment-error" : undefined}
          />
          {validationError && (
            <p id="comment-error" className="field-error" role="alert">
              {validationError}
            </p>
          )}
        </div>

        <button
          type="submit"
          className="btn btn-primary"
          disabled={isSubmitting}
        >
          {isSubmitting ? "Posting..." : "Post Comment"}
        </button>
      </form>
    </section>
  );
}
