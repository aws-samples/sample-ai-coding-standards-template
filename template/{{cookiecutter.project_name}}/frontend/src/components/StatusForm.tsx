import { useState, useEffect } from "react";
import { useAuth } from "@/modules/auth/hooks";
import { get, post } from "aws-amplify/api";
import FormField from "@cloudscape-design/components/form-field";
import Select from "@cloudscape-design/components/select";
import Button from "@cloudscape-design/components/button";
import SpaceBetween from "@cloudscape-design/components/space-between";
import Alert from "@cloudscape-design/components/alert";
import { useToast } from "@/hooks/use-toast";

// Define statusOptions outside component to prevent re-creation on every render
const statusOptions = [
  { label: "Active", value: "active" },
  { label: "Inactive", value: "inactive" },
  { label: "Pending", value: "pending" },
];

const StatusForm = () => {
  console.log("[StatusForm] Component rendering");

  const { user, isAuthenticated } = useAuth();
  const { toast } = useToast();

  console.log("[StatusForm] Auth state:", {
    isAuthenticated,
    userId: user?.userId,
  });

  const [selectedStatus, setSelectedStatus] = useState<{
    label?: string;
    value?: string;
  } | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isFetching, setIsFetching] = useState(true);

  // Fetch current status on mount
  useEffect(() => {
    console.log("[StatusForm] useEffect triggered", {
      isAuthenticated,
      user: user?.userId,
    });

    const fetchCurrentStatus = async () => {
      if (!isAuthenticated || !user) {
        console.log(
          "[StatusForm] Skipping fetch - not authenticated or no user",
        );
        setIsFetching(false);
        return;
      }

      try {
        console.log(
          "[StatusForm] Fetching current status for user:",
          user.userId,
        );

        const restOperation = get({
          apiName: "api",
          path: "/status",
          options: {
            queryParams: {
              user_id: user.userId,
            },
          },
        });

        const response = await restOperation.response;
        const responseData = await response.body.json();
        console.log("[StatusForm] Current status fetched:", responseData);

        // Check if response contains an error (404 or other errors)
        if (responseData.error) {
          console.log("[StatusForm] Error in response, defaulting to Active");
          setSelectedStatus({ label: "Active", value: "active" });
          return;
        }

        // Set the selected status based on API response
        const currentStatus = statusOptions.find(
          (opt) => opt.value === responseData.status,
        );
        if (currentStatus) {
          setSelectedStatus(currentStatus);
        }
      } catch (error: unknown) {
        console.error("[StatusForm] Error fetching status:", error);

        // If status not found (404) or any error, default to Active
        // This handles new users who don't have a status yet
        console.log("[StatusForm] Defaulting to Active status");
        setSelectedStatus({ label: "Active", value: "active" });
      } finally {
        setIsFetching(false);
      }
    };

    fetchCurrentStatus();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isAuthenticated, user?.userId]);

  const handleStatusUpdate = async () => {
    if (!selectedStatus) {
      toast({
        title: "No status selected",
        description: "Please select a status to update",
        variant: "destructive",
      });
      return;
    }

    if (!isAuthenticated || !user) {
      toast({
        title: "Authentication required",
        description: "Please sign in to update status",
        variant: "destructive",
      });
      return;
    }

    setIsLoading(true);

    try {
      // Use Amplify API - Authorization header is added automatically via global config
      console.log("[StatusForm] Making API request to: api /status");
      console.log("[StatusForm] Request body:", {
        user_id: user.userId,
        status: selectedStatus.value,
      });

      const restOperation = post({
        apiName: "api",
        path: "/status",
        options: {
          body: {
            user_id: user.userId,
            status: selectedStatus.value,
          },
        },
      });

      console.log("[StatusForm] Waiting for response...");
      const { body } = await restOperation.response;
      const responseData = await body.json();
      console.log("[StatusForm] Response received:", responseData);

      toast({
        title: "Status updated",
        description: `User status changed to ${selectedStatus.label || selectedStatus.value}`,
      });
    } catch (error) {
      console.error("[StatusForm] Error occurred:", error);
      console.error("[StatusForm] Error details:", {
        message: error instanceof Error ? error.message : "Unknown error",
        stack: error instanceof Error ? error.stack : undefined,
        error,
      });

      toast({
        title: "Update failed",
        description:
          error instanceof Error ? error.message : "Failed to update status",
        variant: "destructive",
        duration: 10000, // Keep error toasts visible longer for tests
      });
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="max-w-2xl">
      <SpaceBetween size="m">
        <Alert type="info" header="User Status Management">
          Update the status for this user account. Changes take effect
          immediately.
        </Alert>

        <FormField
          label="Current Status"
          description="Select the new user status"
        >
          <div className="flex gap-3 items-end">
            <div className="flex-1">
              <Select
                selectedOption={selectedStatus}
                onChange={({ detail }) =>
                  setSelectedStatus(detail.selectedOption)
                }
                options={statusOptions}
                placeholder="Choose a status"
                disabled={isLoading || isFetching}
                statusType={isFetching ? "loading" : undefined}
              />
            </div>
            <Button
              variant="primary"
              onClick={handleStatusUpdate}
              loading={isLoading}
              disabled={isFetching}
            >
              Update Status
            </Button>
          </div>
          {selectedStatus && !isFetching && (
            <div className="mt-2 text-sm text-gray-600">
              Current status:{" "}
              <span className="font-semibold">
                {selectedStatus.value?.toUpperCase()}
              </span>
            </div>
          )}
        </FormField>
      </SpaceBetween>
    </div>
  );
};

export default StatusForm;
