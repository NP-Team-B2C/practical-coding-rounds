import express, { type NextFunction, type Request, type Response } from "express";
import { seededStore } from "./data/seed.js";
import type { Store } from "./data/store.js";
import { AppError } from "./errors.js";
import { adminRoutes } from "./routes/admin.js";
import { cartRoutes } from "./routes/carts.js";
import { orderRoutes } from "./routes/orders.js";
import { productRoutes } from "./routes/products.js";

export function createApp(store: Store = seededStore()) {
  const app = express();
  app.use(express.json());

  app.get("/health", (_req, res) => {
    res.json({ status: "ok" });
  });
  app.use("/products", productRoutes(store));
  app.use("/carts", cartRoutes(store));
  app.use("/orders", orderRoutes(store));
  app.use("/admin", adminRoutes(store));

  app.use((_req, res) => {
    res.status(404).json({ error: "not_found", message: "no such endpoint" });
  });
  // Express 5 forwards thrown errors (sync or async) to this handler.
  app.use((err: unknown, _req: Request, res: Response, _next: NextFunction) => {
    if (err instanceof AppError) {
      res.status(err.status).json({ error: err.code, message: err.message });
      return;
    }
    if (err instanceof SyntaxError) {
      res.status(400).json({ error: "bad_json", message: "request body is not valid JSON" });
      return;
    }
    console.error(err);
    res.status(500).json({ error: "internal", message: "something went wrong" });
  });
  return app;
}
