import React, { useState, useEffect } from 'react';
import {
  Box,
  Grid,
  Card,
  CardContent,
  Typography,
  Button,
  Chip,
  LinearProgress,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Stack,
} from '@mui/material';
import {
  TrendingUp,
  TrendingDown,
  Warning,
  CheckCircle,
} from '@mui/icons-material';

const Home: React.FC = () => {
  const [summary, setSummary] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Fetch data from API
    fetch('/api/home/summary')
      .then(res => res.json())
      .then(data => {
        setSummary(data);
        setLoading(false);
      })
      .catch(err => {
        console.error('Error fetching summary:', err);
        // Use mock data for demo
        setSummary({
          total_pnl: 45200000,
          max_var_utilization: 91,
          max_var_desk: 'FX Options',
          approval_count: 4,
          active_positions: 3241,
          last_updated: new Date().toISOString(),
          desks: [
            { desk: 'IR Trading', total_pnl_usd: 12300000, var_utilization_pct: 81, status: 'warning' },
            { desk: 'FX Options', total_pnl_usd: 8100000, var_utilization_pct: 91, status: 'alert' },
            { desk: 'Credit', total_pnl_usd: 6200000, var_utilization_pct: 81, status: 'warning' },
            { desk: 'Equity', total_pnl_usd: 18600000, var_utilization_pct: 34, status: 'normal' },
          ],
          approval_requests: [
            { request_id: 1, wf_type: 'LIMIT_CHANGE', title: 'FX Options VaR ¥20M→¥25M', requested_by: 'J.Tanaka' },
            { request_id: 2, wf_type: 'MODEL_PROMO', title: 'ir_curve_jpy v3 本番昇格申請', requested_by: 'K.Sato' },
          ],
        });
        setLoading(false);
      });
  }, []);

  if (loading || !summary) {
    return <LinearProgress />;
  }

  const formatCurrency = (value: number) => {
    return `¥${(value / 1000000).toFixed(1)}M`;
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'alert': return 'error';
      case 'warning': return 'warning';
      default: return 'success';
    }
  };

  return (
    <Box>
      <Typography variant="h4" sx={{ mb: 3, fontWeight: 700 }}>
        Risk Summary
      </Typography>

      {/* KPI Cards */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="text.secondary" variant="body2" gutterBottom>
                Total PnL
              </Typography>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <Typography variant="h4" sx={{ fontWeight: 700, color: 'success.main' }}>
                  {formatCurrency(summary.total_pnl)}
                </Typography>
                <TrendingUp color="success" />
              </Box>
              <Typography variant="caption" color="text.secondary">
                前日比+¥3.4M
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="text.secondary" variant="body2" gutterBottom>
                最高VaR利用率
              </Typography>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <Typography variant="h4" sx={{ fontWeight: 700, color: 'error.main' }}>
                  {summary.max_var_utilization}%
                </Typography>
                <Warning color="error" />
              </Box>
              <Typography variant="caption" color="text.secondary">
                {summary.max_var_desk}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="text.secondary" variant="body2" gutterBottom>
                承認待ち件数
              </Typography>
              <Typography variant="h4" sx={{ fontWeight: 700, color: 'primary.main' }}>
                {summary.approval_count}件
              </Typography>
              <Typography variant="caption" color="text.secondary">
                クリックで詳細
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="text.secondary" variant="body2" gutterBottom>
                アクティブポジション
              </Typography>
              <Typography variant="h4" sx={{ fontWeight: 700 }}>
                {summary.active_positions.toLocaleString()}
              </Typography>
              <Typography variant="caption" color="text.secondary">
                本日 +82
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Desk Summary Table */}
      <Card sx={{ mb: 4 }}>
        <CardContent>
          <Typography variant="h6" sx={{ mb: 2, fontWeight: 600 }}>
            デスク別サマリ
          </Typography>
          <TableContainer>
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>デスク</TableCell>
                  <TableCell align="right">PnL (USD)</TableCell>
                  <TableCell align="right">VaR利用率</TableCell>
                  <TableCell>ステータス</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {summary.desks.map((desk: any) => (
                  <TableRow key={desk.desk} hover>
                    <TableCell>{desk.desk}</TableCell>
                    <TableCell align="right" sx={{ fontWeight: 600, color: 'success.main' }}>
                      {formatCurrency(desk.total_pnl_usd)}
                    </TableCell>
                    <TableCell align="right">
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, justifyContent: 'flex-end' }}>
                        <LinearProgress
                          variant="determinate"
                          value={desk.var_utilization_pct}
                          sx={{
                            width: 100,
                            height: 8,
                            borderRadius: 1,
                            bgcolor: 'grey.200',
                            '& .MuiLinearProgress-bar': {
                              bgcolor: getStatusColor(desk.status) + '.main',
                            },
                          }}
                        />
                        <Typography variant="body2" sx={{ minWidth: 45 }}>
                          {desk.var_utilization_pct}%
                        </Typography>
                      </Box>
                    </TableCell>
                    <TableCell>
                      <Chip
                        label={desk.status === 'alert' ? '警告' : desk.status === 'warning' ? '注意' : '正常'}
                        color={getStatusColor(desk.status) as any}
                        size="small"
                        icon={desk.status === 'normal' ? <CheckCircle /> : <Warning />}
                      />
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        </CardContent>
      </Card>

      {/* Approval Requests */}
      <Card sx={{ mb: 4 }}>
        <CardContent>
          <Typography variant="h6" sx={{ mb: 2, fontWeight: 600 }}>
            承認待ち
          </Typography>
          <Stack spacing={2}>
            {summary.approval_requests.map((req: any) => (
              <Paper key={req.request_id} sx={{ p: 2, border: 1, borderColor: 'divider' }}>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <Box>
                    <Chip label={req.wf_type} size="small" color="primary" sx={{ mr: 1 }} />
                    <Typography variant="body1" component="span" sx={{ fontWeight: 600 }}>
                      {req.title}
                    </Typography>
                    <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
                      申請者: {req.requested_by}
                    </Typography>
                  </Box>
                  <Stack direction="row" spacing={1}>
                    <Button variant="contained" color="success" size="small">
                      承認
                    </Button>
                    <Button variant="outlined" color="error" size="small">
                      却下
                    </Button>
                    <Button variant="outlined" size="small">
                      詳細
                    </Button>
                  </Stack>
                </Box>
              </Paper>
            ))}
          </Stack>
        </CardContent>
      </Card>

      {/* Demo Scenario Triggers */}
      <Card>
        <CardContent>
          <Typography variant="h6" sx={{ mb: 2, fontWeight: 600 }}>
            デモシナリオトリガー [SHOWTIME]
          </Typography>
          <Stack direction="row" spacing={2}>
            <Button variant="contained" color="warning">
              大口約定 IR
            </Button>
            <Button variant="contained" color="error">
              利上げ +50bps
            </Button>
            <Button variant="contained" color="error">
              リミット接近 FX
            </Button>
            <Button variant="contained" color="primary">
              EOD実行
            </Button>
          </Stack>
        </CardContent>
      </Card>
    </Box>
  );
};

export default Home;
