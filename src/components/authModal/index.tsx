import { useAuth } from "@clerk/expo";
import { AuthContent } from "./AuthContent";
import { useEffect } from "react";
import { Modal } from "react-native";

type Props = {
  visible: boolean;
  onClose: () => void;
};

export function AuthModal({ visible, onClose }: Props) {
  // Plain useAuth: treatPendingAsSignedOut defaults to false. This app never
  // uses session tasks (no useSession(), orgs, or MFA), so the explicit flag
  // was unnecessary. The central RootLayoutNav guard handles route transitions.
  const { isLoaded, isSignedIn } = useAuth();

  // Close sheet as soon as sign-in completes.
  useEffect(() => {
    if (visible && isLoaded && isSignedIn) onClose();
  }, [visible, isLoaded, isSignedIn, onClose]);

  return (
    <Modal
      animationType="slide"
      visible={visible}
      presentationStyle="pageSheet"
      onRequestClose={onClose}
    >
      <AuthContent onDismiss={onClose} />
    </Modal>
  );
}
