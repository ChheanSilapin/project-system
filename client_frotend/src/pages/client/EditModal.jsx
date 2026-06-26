import { useClientQueryById } from "../../hooks/queries/useClient";
import { useUpdateClientMutation } from "../../hooks/mutation/useClient";
import { UpdateClient } from "../../schemas/Client";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { useEffect } from "react";
import Dialog from "@mui/material/Dialog";
import DialogTitle from "@mui/material/DialogTitle";
import Box from "@mui/material/Box";
import CircularProgress from "@mui/material/CircularProgress";
import DialogContent from "@mui/material/DialogContent";
import TextField from "@mui/material/TextField";
import Button from "@mui/material/Button";
import IconButton from "@mui/material/IconButton";
import { X } from "lucide-react";
import DialogActions from "@mui/material/DialogActions";

export default function EditModal({ open, onClose, client }) {
    const { data, isLoading } = useClientQueryById(client?.id);
    const { mutate, isPending } = useUpdateClientMutation(client?.id);
    const { register, handleSubmit, reset, formState: { errors } } = useForm({
        resolver: zodResolver(UpdateClient),
        defaultValues: {
            name: '',
            email: '',
            phone: '',
            description: '',

        },
    });
    useEffect(() => {
        if (data) {
            reset({
                name: data.name,
                email: data.email,
                phone: data.phone,
                description: data.description,
            });
        }
    }, [data, reset]);

    useEffect(() => {
        if (!open) {
            reset();
        }
    }, [open, reset]);

    const onSubmit = (data) => {
        mutate(data, {
            onSuccess: () => {
                onClose();
            }
        });
    };
    return (
        <Dialog
            open={open}
            onClose={onClose}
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
                Edit Client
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
                            label="Name"
                            size="small"
                            fullWidth
                            autoFocus
                            {...register('name')}
                            error={!!errors.name}
                            helperText={errors.name?.message}
                            slotProps={{ input: { readOnly: isPending } }}
                        />

                        <TextField
                            label="Email"
                            size="small"
                            fullWidth
                            {...register('email')}
                            error={!!errors.email}
                            helperText={errors.email?.message}
                            slotProps={{ input: { readOnly: isPending } }}
                        />

                        <TextField
                            label="Phone"
                            size="small"
                            fullWidth
                            {...register('phone')}
                            error={!!errors.phone}
                            helperText={errors.phone?.message}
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