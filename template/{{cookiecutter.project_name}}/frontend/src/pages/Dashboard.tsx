import { useNavigate } from "react-router-dom";
import { useAuth } from "@/modules/auth/hooks/useAuth";
import { useOIDCClaims } from "@/modules/auth/hooks/useOIDCClaims";
import { useEffect } from "react";
import AppLayout from "@cloudscape-design/components/app-layout";
import Container from "@cloudscape-design/components/container";
import Header from "@cloudscape-design/components/header";
import SpaceBetween from "@cloudscape-design/components/space-between";
import Button from "@cloudscape-design/components/button";
import ColumnLayout from "@cloudscape-design/components/column-layout";
import Badge from "@cloudscape-design/components/badge";
import StatusForm from "@/components/StatusForm";
import { UserAttributes } from "@/components/UserAttributes";
import Spinner from "@cloudscape-design/components/spinner";
import Alert from "@cloudscape-design/components/alert";

const Dashboard = () => {
  const { user, isAuthenticated, signOut } = useAuth();
  const { claims, loading, error } = useOIDCClaims();
  const navigate = useNavigate();

  useEffect(() => {
    if (!isAuthenticated) {
      navigate("/");
    }
  }, [isAuthenticated, navigate]);

  if (!user) {
    return null;
  }

  const handleLogout = async () => {
    await signOut();
    navigate("/");
  };

  const getStatusColor = (status?: string) => {
    if (!status) return "grey";
    switch (status.toLowerCase()) {
      case "active":
        return "green";
      case "inactive":
        return "red";
      case "pending":
        return "blue";
      default:
        return "grey";
    }
  };

  const getUserInitials = () => {
    const email = user?.signInDetails?.loginId || user?.username || "";
    return email ? email.substring(0, 2).toUpperCase() : "U";
  };

  const formatAttributeName = (key: string) => {
    return key
      .replace(/([A-Z])/g, " $1")
      .replace(/^./, (str) => str.toUpperCase())
      .trim();
  };

  const formatAttributeValue = (key: string, value: string | undefined) => {
    if (!value) return "N/A";

    // Format dates
    if (
      key.toLowerCase().includes("date") ||
      key.toLowerCase().includes("time")
    ) {
      try {
        return new Date(value).toLocaleDateString("en-US", {
          year: "numeric",
          month: "long",
          day: "numeric",
        });
      } catch {
        return value;
      }
    }

    return value;
  };

  return (
    <AppLayout
      navigationHide
      toolsHide
      content={
        <SpaceBetween size="l">
          <Container
            header={
              <Header
                variant="h1"
                actions={
                  <Button onClick={handleLogout} variant="normal">
                    Sign Out
                  </Button>
                }
              >
                User Profile
              </Header>
            }
          >
            <SpaceBetween size="l">
              <div className="flex items-center gap-4 pb-4 border-b border-[hsl(var(--border))]">
                <div className="w-20 h-20 rounded-full bg-[hsl(var(--primary))] flex items-center justify-center text-[hsl(var(--primary-foreground))] text-2xl font-semibold">
                  {getUserInitials()}
                </div>
                <div>
                  <h2 className="text-2xl font-semibold text-[hsl(var(--foreground))]">
                    {user?.signInDetails?.loginId || user?.username || "User"}
                  </h2>
                </div>
              </div>

              <div>
                <h3 className="text-lg font-semibold mb-4 text-[hsl(var(--foreground))]">
                  User Attributes
                </h3>
                <ColumnLayout columns={2} variant="text-grid">
                  <div>
                    <div className="text-sm text-[hsl(var(--muted-foreground))]">
                      Email
                    </div>
                    <div className="font-medium text-[hsl(var(--foreground))]">
                      {user?.signInDetails?.loginId || user?.username || "N/A"}
                    </div>
                  </div>
                  <div>
                    <div className="text-sm text-[hsl(var(--muted-foreground))]">
                      User ID
                    </div>
                    <div className="font-medium text-[hsl(var(--foreground))] text-xs break-all">
                      {user?.userId || "N/A"}
                    </div>
                  </div>
                </ColumnLayout>
              </div>
            </SpaceBetween>
          </Container>

          {loading && (
            <Container>
              <div className="flex items-center justify-center py-8">
                <Spinner size="large" />
                <span className="ml-2">Loading claims...</span>
              </div>
            </Container>
          )}

          {error && (
            <Alert type="error" header="Error loading claims">
              {error.message}
            </Alert>
          )}

          {claims && <UserAttributes claims={claims} />}

          {loading && (
            <Container>
              <div className="flex items-center justify-center py-8">
                <Spinner size="large" />
                <span className="ml-2">Loading claims...</span>
              </div>
            </Container>
          )}

          {error && (
            <Alert type="error" header="Error loading claims">
              {error.message}
            </Alert>
          )}

          {claims && <UserAttributes claims={claims} />}

          <Container header={<Header variant="h2">Status Management</Header>}>
            <StatusForm />
          </Container>
        </SpaceBetween>
      }
      contentType="default"
    />
  );
};

export default Dashboard;
