import { createContext } from "react";

// Backend requests must wait until the current Clerk session is registered.
export const BackendReadyContext = createContext(false);
