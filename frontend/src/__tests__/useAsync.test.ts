import { act, renderHook, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { useAsync } from "../hooks/useAsync";

describe("useAsync", () => {
  it("returns data on successful async call", async () => {
    const fn = vi.fn().mockResolvedValue({ count: 42 });
    const { result } = renderHook(() => useAsync(fn));

    expect(result.current.is_loading).toBe(true);

    await waitFor(() => {
      expect(result.current.is_loading).toBe(false);
    });

    expect(result.current.data).toEqual({ count: 42 });
    expect(result.current.error).toBeNull();
  });

  it("returns error on rejected async call", async () => {
    const fn = vi.fn().mockRejectedValue(new Error("boom"));
    const { result } = renderHook(() => useAsync(fn));

    await waitFor(() => {
      expect(result.current.is_loading).toBe(false);
    });

    expect(result.current.data).toBeNull();
    expect(result.current.error?.message).toBe("boom");
  });

  it("refetch triggers a new call", async () => {
    let callCount = 0;
    const fn = vi.fn().mockImplementation(() => {
      callCount++;
      return Promise.resolve(callCount);
    });

    const { result } = renderHook(() => useAsync(fn));

    await waitFor(() => expect(result.current.is_loading).toBe(false));
    expect(result.current.data).toBe(1);

    act(() => {
      result.current.refetch();
    });

    await waitFor(() => expect(result.current.data).toBe(2));
  });
});
