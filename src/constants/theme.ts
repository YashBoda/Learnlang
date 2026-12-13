// constants/theme.ts


export const Colors = {
  transparent: "transparent",
  mediaOverlay: "rgba(0,0,0,0.65)",
  mediaMuted: "rgba(255,255,255,0.85)",
  mediaTrack: "rgba(255,255,255,0.35)",
  tertiaryFixedDim: "#ffb596",
  secondaryFixedDim: "#b9c7df",
  onTertiaryFixed: "#360f00",
  tertiaryContainer: "#bc4800",
  tertiaryFixed: "#ffdbcd",
  onTertiaryFixedVariant: "#7d2d00",
  onTertiaryContainer: "#ffede6",
  mainBlack: "#000000",
  background: "#f9f9ff",
  secondaryFixed: "#d5e3fc",
  onTertiary: "#ffffff",
  onPrimaryFixedVariant: "#003ea8",
  onSecondaryFixed: "#0d1c2e",
  secondary: "#515f74",
  onBackground: "#141b2b",
  secondaryContainer: "#d5e3fc",
  backdrop: "#00000099",
  primaryFixedDim: "#b4c5ff",
  surfaceVariant: "#dce2f7",
  errorContainer: "#ffdad6",
  outlineVariant: "#c3c6d7",
  onSurfaceVariant: "#434655",
  darkGrayPrimary: "#A9A9A9",
  primary: "#004ac6",
  onSurface: "#141b2b",
  onErrorContainer: "#93000a",

  surfaceContainerHigh: "#e1e8fd",
  surfaceDim: "#d3daef",
  outline: "#737686",
  surfaceContainerLowest: "#ffffff",
  surfaceContainer: "#e9edff",
  surfaceBright: "#f9f9ff",
  surface: "#f9f9ff",

  onPrimaryFixed: "#00174b",
  onPrimaryContainer: "#eeefff",
  surfaceTint: "#0053db",
  onSecondaryFixedVariant: "#3a485b",
  onPrimary: "#ffffff",

  surfaceContainerLow: "#f1f3ff",
  inverseSurface: "#293040",
  primaryContainer: "#2563eb",
  onSecondary: "#ffffff",
  onSecondaryContainer: "#57657a",
  inverseOnSurface: "#edf0ff",

  primaryFixed: "#dbe1ff",
  onError: "#ffffff",
  surfaceContainerHighest: "#dce2f7",
  darkCharcoal: "#222222",
  tertiary: "#943700",
  inversePrimary: "#b4c5ff",
  error: "#ba1a1a",
} as const;

export const BorderRadius = {
  DEFAULT: 4,
  lg: 8,
  xl: 12,
  card: 16,
  hero: 24,
  full: 9999,
} as const;

export const Spacing = {
  none: 0,
  space2xs: 2,
  spaceHalf: 6,
  space10: 10,
  space12: 12,
  space20: 20,
  space2xl: 48,
  space3xl: 64,
  gutter: 16,
  spaceLg: 24,
  spaceXs: 4,
  margin: 16,
  spaceMd: 16,
  spaceSm: 8,
  spaceXl: 32,
} as const;

// Logical pixels keep layouts stable on tablets and short landscape screens.
// React Native applies the user's font scaling to these type sizes itself.
export const Layout = {
  contentMaxWidth: 640,
  dialogMaxWidth: 400,
  touchTarget: 48,
  avatar: 64,
  heroIcon: 72,
  thumbnailWidth: 88,
  thumbnailHeight: 124,
} as const;

export const Opacity = { pressed: 0.8, disabled: 0.45 } as const;

export const FontFamily = {
  headlineLg: "Inter",
  headlineMd: "Inter",
  labelLg: "Inter",
  labelSm: "Inter",
  bodyMd: "Inter",
  bodyLg: "Inter",
  headlineSm: "Inter",
  bodySm: "Inter",
  labelMd: "Inter",
} as const;

export const FontSize = {
  headlineLg: {
    fontSize: 30,
    lineHeight: 36,
    letterSpacing: -0.6, // -0.02em
    fontWeight: "700" as const,
  },

  headlineMd: {
    fontSize: 22,
    lineHeight: 28,
    letterSpacing: -0.22, // -0.01em
    fontWeight: "600" as const,
  },

  labelLg: {
    fontSize: 14,
    lineHeight: 20,
    letterSpacing: 0.14, // 0.01em
    fontWeight: "600" as const,
  },

  labelSm: {
    fontSize: 11,
    lineHeight: 14,
    letterSpacing: 0.33, // 0.03em
    fontWeight: "500" as const,
  },

  bodyMd: {
    fontSize: 14,
    lineHeight: 20,
    fontWeight: "400" as const,
  },

  bodyLg: {
    fontSize: 16,
    lineHeight: 24,
    fontWeight: "400" as const,
  },

  headlineSm: {
    fontSize: 18,
    lineHeight: 24,
    fontWeight: "600" as const,
  },

  bodySm: {
    fontSize: 12,
    lineHeight: 16,
    fontWeight: "400" as const,
  },

  labelMd: {
    fontSize: 12,
    lineHeight: 16,
    letterSpacing: 0.24, // 0.02em
    fontWeight: "500" as const,
  },
} as const;
