import { useForm, useFieldArray, Controller } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import Dialog from "@mui/material/Dialog";
import DialogTitle from "@mui/material/DialogTitle";
import DialogContent from "@mui/material/DialogContent";
import DialogActions from "@mui/material/DialogActions";
import Button from "@mui/material/Button";
import TextField from "@mui/material/TextField";
import Box from "@mui/material/Box";
import Typography from "@mui/material/Typography";
import IconButton from "@mui/material/IconButton";
import MenuItem from "@mui/material/MenuItem";
import CircularProgress from "@mui/material/CircularProgress";
import Paper from "@mui/material/Paper";
import Select from "@mui/material/Select";
import InputLabel from "@mui/material/InputLabel";
import FormControl from "@mui/material/FormControl";
import FormHelperText from "@mui/material/FormHelperText";
import OutlinedInput from "@mui/material/OutlinedInput";
import Chip from "@mui/material/Chip";
import { X, Plus, Trash2 } from "lucide-react";
import { CreateClient } from "../../schemas/Client";
import { useClientMutation } from "../../hooks/mutation/useClient";
import { useDeveloperQuery } from "../../hooks/queries/useDeveloper";
import { getTodayStr, STATUS_OPTIONS } from "../../utils/helper";

const defaultValues = {
  name: "",
  email: "",
  phone: "",
  description: "",
  project_name: "",
  project_description: "",
  status: "planned",
  components: [
    {
      key: "",
      repo_url: "",
      app_url: "",
      server_url: "",
      start_at: getTodayStr(),
      completed_at: getTodayStr(),
      developer_ids: [],
    },
  ],
};

export default function AddClientModal({ open, onClose }) {
  const { mutate, isPending } = useClientMutation();
  const { data: developers = [] } = useDeveloperQuery();

  const {
    register,
    handleSubmit,
    control,
    reset,
    watch,
    formState: { errors },
  } = useForm({
    resolver: zodResolver(CreateClient),
    defaultValues,
  });

  const watchComponents = watch("components");

  const { fields, append, remove } = useFieldArray({
    control,
    name: "components",
  });

  const onSubmit = (data) => {
    mutate(data, {
      onSuccess: () => {
        reset(defaultValues);
        onClose();
      },
    });
  };

  const handleClose = () => {
    reset(defaultValues);
    onClose();
  };

  return (
    <Dialog
      open={open}
      onClose={isPending ? undefined : handleClose}
      maxWidth="md"
      fullWidth
      disableEnforceFocus
      disableRestoreFocus
      slotProps={{ paper: { sx: { borderRadius: 2 } } }}
    >
      <DialogTitle
        sx={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          pb: 1,
        }}
      >
        Add Client & Project
        <IconButton
          size="small"
          onClick={handleClose}
          sx={{ pointerEvents: isPending ? "none" : "auto" }}
        >
          <X size={18} />
        </IconButton>
      </DialogTitle>

      <Box component="form" onSubmit={handleSubmit(onSubmit)} noValidate>
        <DialogContent sx={{ display: "flex", flexDirection: "column", gap: 3, pt: 1 }}>
          {/* Client Details */}
          <Box>
            <Typography variant="subtitle2" color="primary" sx={{ mb: 2 }}>
              Client Details
            </Typography>
            <Box sx={{ display: "grid", gridTemplateColumns: { xs: "1fr", sm: "repeat(3, 1fr)" }, gap: 2 }}>
              <TextField
                label="Client Name"
                size="small"
                fullWidth
                {...register("name")}
                error={!!errors.name}
                helperText={errors.name?.message}
                slotProps={{ input: { readOnly: isPending } }}
              />
              <TextField
                label="Email"
                type="email"
                size="small"
                fullWidth
                {...register("email")}
                error={!!errors.email}
                helperText={errors.email?.message}
                slotProps={{ input: { readOnly: isPending } }}
              />
              <TextField
                label="Phone"
                size="small"
                fullWidth
                {...register("phone")}
                error={!!errors.phone}
                helperText={errors.phone?.message}
                slotProps={{ input: { readOnly: isPending } }}
              />
              <TextField
                label="Client Description"
                size="small"
                fullWidth
                {...register("description")}
                error={!!errors.description}
                helperText={errors.description?.message}
                slotProps={{ input: { readOnly: isPending } }}
              />
            </Box>
          </Box>

          {/* Project */}
          <Box>
            <Typography variant="subtitle2" color="primary" sx={{ mb: 2 }}>
              Project
            </Typography>
            <Box sx={{ display: "grid", gridTemplateColumns: { xs: "1fr", sm: "repeat(3, 1fr)" }, gap: 2 }}>
              <TextField
                label="Project Name"
                size="small"
                fullWidth
                {...register("project_name")}
                error={!!errors.project_name}
                helperText={errors.project_name?.message}
                slotProps={{ input: { readOnly: isPending } }}
              />
              <TextField
                label="Project Description"
                size="small"
                fullWidth
                {...register("project_description")}
                error={!!errors.project_description}
                helperText={errors.project_description?.message}
                slotProps={{ input: { readOnly: isPending } }}
              />
              <TextField
                select
                label="Status"
                size="small"
                fullWidth
                {...register("status")}
                error={!!errors.status}
                helperText={errors.status?.message}
                slotProps={{ input: { readOnly: isPending } }}
                defaultValue="planned"
              >
                {STATUS_OPTIONS.map((option) => (
                  <MenuItem key={option} value={option}>
                    {option.charAt(0).toUpperCase() + option.slice(1)}
                  </MenuItem>
                ))}
              </TextField>
            </Box>
          </Box>

          {/* Components */}
          <Box>
            <Box sx={{ display: "flex", justifyContent: "space-between", alignItems: "center", mb: 2 }}>
              <Typography variant="subtitle2" color="primary">
                Project Components Details
              </Typography>
              <Button
                size="small"
                startIcon={<Plus size={16} />}
                onClick={() =>
                  append({
                    key: "",
                    repo_url: "",
                    app_url: "",
                    server_url: "",
                    start_at: getTodayStr(),
                    completed_at: getTodayStr(),
                    developer_ids: [],
                  })
                }
                sx={{ pointerEvents: isPending ? "none" : "auto" }}
              >
                Add Component
              </Button>
            </Box>

            {errors.components?.root?.message && (
              <Typography color="error" variant="caption" sx={{ mb: 2, display: "block" }}>
                {errors.components.root.message}
              </Typography>
            )}

            <Box sx={{ display: "flex", flexDirection: "column", gap: 2 }}>
              {fields.map((field, index) => (
                <Paper key={field.id} variant="outlined" sx={{ p: 2, position: "relative" }}>
                  <IconButton
                    size="small"
                    color="error"
                    onClick={() => remove(index)}
                    sx={{ position: "absolute", top: 8, right: 8, pointerEvents: isPending ? "none" : "auto" }}
                  >
                    <Trash2 size={16} />
                  </IconButton>

                  <Typography variant="body2" fontWeight={600} sx={{ mb: 2 }}>
                    Component #{index + 1}
                  </Typography>

                  <Box sx={{ display: "grid", gridTemplateColumns: { xs: "1fr", sm: "repeat(3, 1fr)" }, gap: 2 }}>
                    <TextField
                      label="Component Name"
                      size="small"
                      fullWidth
                      {...register(`components.${index}.key`)}
                      error={!!errors.components?.[index]?.key}
                      helperText={errors.components?.[index]?.key?.message}
                      slotProps={{ input: { readOnly: isPending } }}
                    />
                    <TextField
                      label="Git URL"
                      size="small"
                      fullWidth
                      {...register(`components.${index}.repo_url`)}
                      error={!!errors.components?.[index]?.repo_url}
                      helperText={errors.components?.[index]?.repo_url?.message}
                      slotProps={{ input: { readOnly: isPending } }}
                    />
                    <TextField
                      label="Domain Name"
                      size="small"
                      fullWidth
                      {...register(`components.${index}.app_url`)}
                      error={!!errors.components?.[index]?.app_url}
                      helperText={errors.components?.[index]?.app_url?.message}
                      slotProps={{ input: { readOnly: isPending } }}
                    />
                    <TextField
                      label="Server URL"
                      size="small"
                      fullWidth
                      {...register(`components.${index}.server_url`)}
                      error={!!errors.components?.[index]?.server_url}
                      helperText={errors.components?.[index]?.server_url?.message}
                      slotProps={{ input: { readOnly: isPending } }}
                    />

                    <TextField
                      label="Start Date"
                      type="date"
                      size="small"
                      fullWidth
                      {...register(`components.${index}.start_at`)}
                      error={!!errors.components?.[index]?.start_at}
                      helperText={errors.components?.[index]?.start_at?.message}
                      slotProps={{
                        input: { readOnly: isPending },
                        inputLabel: { shrink: true },
                        htmlInput: { max: watchComponents?.[index]?.completed_at || "" }
                      }}
                    />
                    <TextField
                      label="Completed Date"
                      type="date"
                      size="small"
                      fullWidth
                      {...register(`components.${index}.completed_at`)}
                      error={!!errors.components?.[index]?.completed_at}
                      helperText={errors.components?.[index]?.completed_at?.message}
                      slotProps={{
                        input: { readOnly: isPending },
                        inputLabel: { shrink: true },
                        htmlInput: { min: watchComponents?.[index]?.start_at || "" }
                      }}
                    />

                    <FormControl
                      size="small"
                      fullWidth
                      error={!!errors.components?.[index]?.developer_ids}
                    >
                      <InputLabel id={`dev-select-label-${index}`}>Developers</InputLabel>
                      <Controller
                        name={`components.${index}.developer_ids`}
                        control={control}
                        render={({ field }) => (
                          <Select
                            {...field}
                            labelId={`dev-select-label-${index}`}
                            multiple
                            input={<OutlinedInput label="Developers" readOnly={isPending} />}
                            renderValue={(selected) => (
                              <Box sx={{ display: "flex", flexWrap: "wrap", gap: 0.5 }}>
                                {selected.map((value) => {
                                  const dev = developers.find((d) => d.id === value);
                                  return <Chip key={value} label={dev?.name || value} size="small" />;
                                })}
                              </Box>
                            )}
                          >
                            {developers.map((dev) => (
                              <MenuItem key={dev.id} value={dev.id}>
                                {dev.name} ({dev.position})
                              </MenuItem>
                            ))}
                          </Select>
                        )}
                      />
                      {errors.components?.[index]?.developer_ids && (
                        <FormHelperText>{errors.components[index].developer_ids.message}</FormHelperText>
                      )}
                    </FormControl>
                  </Box>
                </Paper>
              ))}
            </Box>
          </Box>
        </DialogContent>

        <DialogActions sx={{ px: 3, pb: 2 }}>
          <Button
            onClick={handleClose}
            sx={{ pointerEvents: isPending ? "none" : "auto", opacity: isPending ? 0.7 : 1 }}
            size="small"
          >
            Cancel
          </Button>
          <Button
            type="submit"
            variant="contained"
            size="small"
            sx={{
              pointerEvents: isPending ? "none" : "auto",
              opacity: isPending ? 0.7 : 1,
            }}
            startIcon={isPending ? <CircularProgress size={16} color="inherit" /> : null}
          >
            {isPending ? "Creating…" : "Create"}
          </Button>
        </DialogActions>
      </Box>
    </Dialog>
  );
}
