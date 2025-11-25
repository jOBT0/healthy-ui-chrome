export {};

declare global {
  interface Window {
    __AUTH_HELPERS__?: {
      handleSuccess: (newSession: any) => void;
      handleClose: () => void;
    };
  }
}
