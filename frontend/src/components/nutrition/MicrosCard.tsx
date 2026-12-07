import { Box, LinearProgress, Skeleton, Typography } from "@mui/material";
import { MICRO_STRINGS as S } from "../../constants/microStrings";
import { useMicros } from "../../hooks/queries/useNutritionQueries";
import { queryErrorMessage } from "../../hooks/queries/queryHelpers";
import { ErrorState } from "../ui/ErrorState";
import { SectionCard } from "../ui/SectionCard";
import { microsCardStyles as styles } from "./MicrosCard.styles";

/** Today's iron, calcium, vitamins and more, each against its daily need. */
export function MicrosCard() {
  const query = useMicros();
  const data = query.data;
  const error = queryErrorMessage(query.error, S.loadError);

  return (
    <SectionCard title={S.title} subtitle={S.subtitle}>
      {query.isPending && <Skeleton variant="rounded" height={160} />}
      {error && !data && (
        <ErrorState message={error} onRetry={() => query.refetch()} />
      )}
      {data && data.total_items === 0 && (
        <Typography variant="body2" color="text.secondary">
          {S.empty}
        </Typography>
      )}
      {data && data.total_items > 0 && (
        <>
          <Box sx={styles.grid}>
            {data.nutrients.map((n) => {
              const share = n.target ? (n.amount / n.target) * 100 : 0;
              return (
                <Box key={n.key} sx={styles.row}>
                  <Box sx={styles.head}>
                    <Typography variant="body2">{S.names[n.key]}</Typography>
                    <Typography variant="caption" color="text.secondary">
                      {S.amount(n.amount, n.target, S.units[n.unit])}
                    </Typography>
                  </Box>
                  <LinearProgress
                    variant="determinate"
                    color={
                      share >= 100
                        ? "success"
                        : share >= 50
                          ? "primary"
                          : "warning"
                    }
                    value={Math.min(100, share)}
                    sx={styles.bar}
                  />
                </Box>
              );
            })}
          </Box>
          <Typography variant="caption" color="text.secondary" sx={styles.note}>
            {S.coverage(data.covered_items, data.total_items)}
          </Typography>
        </>
      )}
    </SectionCard>
  );
}
