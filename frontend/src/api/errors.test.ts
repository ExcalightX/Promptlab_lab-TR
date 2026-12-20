import { ApiError, messageForStatus, NETWORK_ERROR, SERVER_ERROR, userFacingMessage } from "./errors";

describe("Merkezi hata mesajları", () => {
  it("ağ ve 5xx için ayrı Türkçe mesaj döner", () => {
    expect(NETWORK_ERROR).not.toBe(SERVER_ERROR);
    expect(messageForStatus(500, "yedek")).toBe(SERVER_ERROR);
    expect(messageForStatus(503, "yedek")).toBe(SERVER_ERROR);
  });

  it("ApiError mesajını kullanıcıya iletir, diğer hatalarda genel mesaj kullanır", () => {
    expect(userFacingMessage(new ApiError(0, NETWORK_ERROR))).toBe(NETWORK_ERROR);
    expect(userFacingMessage(new Error("SQLSTATE"))).toBe(
      "İşlem tamamlanamadı. Lütfen tekrar deneyin.",
    );
  });
});
