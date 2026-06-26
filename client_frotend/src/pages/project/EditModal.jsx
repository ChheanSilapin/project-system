import { useProjectQueryById } from "../../hooks/queries/useProject";
import { useUpdateProjectMutation } from "../../hooks/mutation/useProject";
import { useForm, Controller } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { UpdateProject } from "../../schemas/Project";
import { useEffect } from "react";
import Dialog from "@mui/material/Dialog";
import DialogTitle from "@mui/material/DialogTitle";
import DialogContent from "@mui/material/DialogContent";
import DialogActions from "@mui/material/DialogActions";
import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import TextField from "@mui/material/TextField";
import CircularProgress from "@mui/material/CircularProgress";
import IconButton from "@mui/material/IconButton";
import MenuItem from "@mui/material/MenuItem";
import { X } from "lucide-react";
import { STATUS_OPTIONS } from "../../utils/helper";

export default function EditModal({ open, onClose, project }) {
    const { data, isLoading } = useProjectQueryById(project?.id);
    const { mutate, isPending } = useUpdateProjectMutation(project?.id);

    const {
        register,
        handleSubmit,
        reset,
        watch,
        control,
        formState: { errors },
    } = useForm({
        resolver: zodResolver(UpdateProject),
        defaultValues: {
            project_name: "",
            description: "",
            start_at: "",
            completed_at: "",
            status: "planned",
        },
    });

    const watchStartAt = watch("start_at");
    const watchCompletedAt = watch("completed_at");

    useEffect(() => {
        if (data) {
            reset({
                project_name: data.project_name || "",
                description: data.description || "",
                start_at: data.start_at ? data.start_at.split('T')[0] : "",
                completed_at: data.completed_at ? data.completed_at.split('T')[0] : "",
                status: data.status || "planned",
            });
        }
    }, [data, reset]);

    useEffect(() => {
        if (!open) {
            reset();
        }
    }, [open, reset]);

    const onSubmit = (formData) => {
        mutate(formData, {
            onSuccess: () => {
                onClose();
            },
        });
    };

    return (
        <Dialog
            open={open}
            onClose={isPending ? undefined : onClose}
            maxWidth="sm"
            fullWidth
            disableEnforceFocus
            disableRestoreFocus
            slotProps={{ paper: { sx: { borderRadius: 2 } } }}
        >
            <DialogTitle
                sx={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    pb: 1,
                }}
            >
                Edit Project
                <IconButton size="small" onClick={onClose} sx={{ pointerEvents: isPending ? 'none' : 'auto' }}>
                    <X size={18} />
                </IconButton>
            </DialogTitle>

            {isLoading ? (
                <Box sx={{ display: 'flex', justifyContent: 'center', p: 4 }}>
                    <CircularProgress size={32} />
                </Box>
            ) : (
                <Box component="form" onSubmit={handleSubmit(onSubmit)} noValidate>
                    <DialogContent sx={{ display: 'flex', flexDirection: 'column', gap: 2.5, pt: 1 }}>
                        <TextField
                            label="Project Name"
                            size="small"
                            fullWidth
                            autoFocus
                            {...register('project_name')}
                            error={!!errors.project_name}
                            helperText={errors.project_name?.message}
                            slotProps={{ input: { readOnly: isPending } }}
                        />
                        <TextField
                            label="Description"
                            size="small"
                            fullWidth
                            multiline
                            minRows={3}
                            {...register('description')}
                            error={!!errors.description}
                            helperText={errors.description?.message}
                            slotProps={{ input: { readOnly: isPending } }}
                        />
                        <Box sx={{ display: 'flex', gap: 2 }}>
                            <TextField
                                label="Start Date"
                                type="date"
                                size="small"
                                fullWidth
                                {...register('start_at')}
                                error={!!errors.start_at}
                                helperText={errors.start_at?.message}
                                slotProps={{
                                    inputLabel: { shrink: true },
                                    input: { readOnly: isPending },
                                    htmlInput: { max: watchCompletedAt || "" }
                                }}
                            />
                            <TextField
                                label="Completed Date"
                                type="date"
                                size="small"
                                fullWidth
                                {...register('completed_at')}
                                error={!!errors.completed_at}
                                helperText={errors.completed_at?.message}
                                slotProps={{
                                    inputLabel: { shrink: true },
                                    input: { readOnly: isPending },
                                    htmlInput: { min: watchStartAt || "" }
                                }}
                            />
                        </Box>
                        <Controller
                            name="status"
                            control={control}
                            render={({ field }) => (
                                <TextField
                                    {...field}
                                    select
                                    label="Status"
                                    size="small"
                                    fullWidth
                                    error={!!errors.status}
                                    helperText={errors.status?.message}
                                    slotProps={{ input: { readOnly: isPending } }}
                                >
                                    {STATUS_OPTIONS.map((option) => (
                                        <MenuItem key={option} value={option}>
                                            {option.charAt(0).toUpperCase() + option.slice(1)}
                                        </MenuItem>
                                    ))}
                                </TextField>
                            )}
                        />
                    </DialogContent>

                    <DialogActions sx={{ px: 3, pb: 2 }}>
                        <Button
                            onClick={onClose}
                            sx={{ pointerEvents: isPending ? 'none' : 'auto', opacity: isPending ? 0.7 : 1 }}
                            size="small"
                        >
                            Cancel
                        </Button>
                        <Button
                            type="submit"
                            variant="contained"
                            size="small"
                            sx={{
                                pointerEvents: isPending ? 'none' : 'auto',
                                opacity: isPending ? 0.7 : 1,
                            }}
                            startIcon={isPending ? <CircularProgress size={16} color="inherit" /> : null}
                        >
                            {isPending ? 'Saving…' : 'Save'}
                        </Button>
                    </DialogActions>
                </Box>
            )}
        </Dialog>
    );
}   