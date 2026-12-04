package com.lakeside.payments.web;

import com.lakeside.payments.service.TransferRequest;
import com.lakeside.payments.service.TransferResult;
import com.lakeside.payments.service.TransferService;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/transfers")
public class TransferController {
    private final TransferService transfers;

    public TransferController(TransferService transfers) {
        this.transfers = transfers;
    }

    @PostMapping
    public ResponseEntity<Views.TransferView> create(@RequestBody TransferRequest body,
                                                     @RequestHeader(value = "Idempotency-Key", required = false) String key) {
        TransferResult result = transfers.transfer(body, key);
        HttpStatus status = result.created() ? HttpStatus.CREATED : HttpStatus.OK;
        return ResponseEntity.status(status).body(Views.TransferView.of(result.transfer()));
    }

    @GetMapping("/{id}")
    public Views.TransferView get(@PathVariable String id) {
        return Views.TransferView.of(transfers.get(id));
    }
}
