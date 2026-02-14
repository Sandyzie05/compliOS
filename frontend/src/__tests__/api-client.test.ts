import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ApiError, apiClient } from "../api/client";

const BASE = "http://localhost:8000"; // default from client.ts
const mockFetch = vi.fn();

beforeEach(() => {
  vi.stubGlobal("fetch", mockFetch);
});

afterEach(() => {
  vi.restoreAllMocks();
});

describe("apiClient", () => {
  it("GET returns parsed JSON on success", async () => {
    mockFetch.mockResolvedValueOnce({
      ok: true,
      status: 200,
      json: () => Promise.resolve({ id: "1", name: "Acme" }),
    });

    const result = await apiClient.get<{ id: string; name: string }>(
      "/api/companies/1",
    );

    expect(result).toEqual({ id: "1", name: "Acme" });
    expect(mockFetch).toHaveBeenCalledWith(
      `${BASE}/api/companies/1`,
      expect.objectContaining({
        headers: expect.objectContaining({
          "Content-Type": "application/json",
        }),
      }),
    );
  });

  it("POST sends JSON body", async () => {
    mockFetch.mockResolvedValueOnce({
      ok: true,
      status: 201,
      json: () => Promise.resolve({ id: "2" }),
    });

    await apiClient.post("/api/companies", { name: "Test" });

    expect(mockFetch).toHaveBeenCalledWith(
      `${BASE}/api/companies`,
      expect.objectContaining({
        method: "POST",
        body: JSON.stringify({ name: "Test" }),
      }),
    );
  });

  it("throws ApiError on non-ok response", async () => {
    mockFetch.mockResolvedValueOnce({
      ok: false,
      status: 404,
      statusText: "Not Found",
      json: () => Promise.resolve({ detail: "not found" }),
    });

    await expect(apiClient.get("/api/companies/bad")).rejects.toThrow(ApiError);
  });

  it("handles 204 No Content", async () => {
    mockFetch.mockResolvedValueOnce({
      ok: true,
      status: 204,
    });

    const result = await apiClient.delete("/api/companies/1");
    expect(result).toBeUndefined();
  });
});
