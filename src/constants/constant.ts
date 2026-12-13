import { appString } from "./appString";

export type ErrorKind =
  (typeof appString.reelPlayer.erroKind)[keyof typeof appString.reelPlayer.erroKind];

export const ERROR_COPY: Record<ErrorKind, { title: string; message: string }> =
  {
    invalid: {
      title: appString.reelPlayer.errors.invalid.title,
      message: appString.reelPlayer.errors.invalid.message,
    },
    processFailed: {
      title: appString.reelPlayer.errors.processFailed.title,
      message: appString.reelPlayer.errors.processFailed.message,
    },
    fetchFailed: {
      title: appString.reelPlayer.errors.fetchFailed.title,
      message: appString.reelPlayer.errors.fetchFailed.message,
    },
  };

export const STATIC_USER_ID = "d59c55e6-6e01-43fe-a070-914c3a83cdd0";
