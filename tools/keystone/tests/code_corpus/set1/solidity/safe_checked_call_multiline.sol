// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

contract TreasuryPayer {
    address public treasuryRecipientAddress;

    function payTreasury(uint256 amountOwedToTreasury) external {
        (bool transferSucceeded, ) =
            payable(treasuryRecipientAddress).call{value: amountOwedToTreasury}("");
        require(transferSucceeded, "transfer failed");
    }
}
