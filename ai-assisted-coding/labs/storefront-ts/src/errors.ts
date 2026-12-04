// Errors thrown by services. app.ts turns them into { error, message } JSON responses.
export class AppError extends Error {
  constructor(public status: number, public code: string, message: string) {
    super(message);
  }
}

export const notFound = (what: string) => new AppError(404, "not_found", `${what} not found`);
export const invalid = (code: string, message: string) => new AppError(422, code, message);
export const conflict = (code: string, message: string) => new AppError(409, code, message);
